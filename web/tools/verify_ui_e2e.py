# -*- coding: utf-8 -*-
"""
verify_ui_e2e.py
Runnable E2E self-check for WalkList v3 UI/UX & Proposal Sync invariants.
Spins up server.py temporarily if port 8090 is closed, runs Headless Chrome CDP assertions,
and shuts down cleanly.
"""

import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

WEB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, r"C:\Users\jl_rb\Documents\antigravity\Projects\취업준비\프로젝트\관련 파일들")
from capture_walklist_screens import MiniCDP, launch_chrome, set_viewport, wait_map_ready, BASE_URL


def is_port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def rects_overlap(a: dict, b: dict) -> bool:
    return not (
        a["right"] <= b["left"]
        or a["left"] >= b["right"]
        or a["bottom"] <= b["top"]
        or a["top"] >= b["bottom"]
    )


def run_checks():
    tmp_dir = tempfile.mkdtemp(prefix="walklist_e2e_")
    proc, ws_url = launch_chrome(9259, tmp_dir)
    cdp = MiniCDP(ws_url)
    try:
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
            window.__e2eErrors = [];
            window.addEventListener('error', (e) => {
              window.__e2eErrors.push(e.message || String(e.error || 'error'));
            });
            window.addEventListener('unhandledrejection', (e) => {
              window.__e2eErrors.push(String(e.reason || 'unhandledrejection'));
            });
            """
        })

        # 1. Desktop checks (1440x900)
        set_viewport(cdp, 1440, 900, mobile=False, dpr=2.0)
        cdp.call("Page.navigate", {"url": BASE_URL})
        wait_map_ready(cdp)

        # Check A: Detail view has NO vestigial 'vibe' (원클릭 추천) button, only 2 secondary buttons (저장/공유)
        cdp.eval_js("window.__walklistDebug.selectStreet('seoul_seongsu_yeonmu', false)")
        time.sleep(0.5)
        sec_info = cdp.eval_js("""
        (() => {
          const btns = Array.from(document.querySelectorAll('#detail-content-blade .detail-secondary-actions button'));
          return {
            count: btns.length,
            actions: btns.map(b => b.dataset.action),
            hasVibe: Boolean(document.querySelector('[data-action="vibe"]')),
            urlSearch: window.location.search
          };
        })()
        """)
        assert not sec_info["hasVibe"], f"Vestigial vibe button still exists: {sec_info}"
        assert sec_info["actions"] == ["save-detail", "share"], f"Unexpected secondary actions: {sec_info}"
        assert "street=seoul_seongsu_yeonmu" in sec_info["urlSearch"], f"URL state did not sync: {sec_info}"
        print("[PASS] Proposal sync: removed one-click recommend button + URL replaceState synced")

        # Check B: Compare tab moodJump does NOT hijack into detail view
        cdp.eval_js("""
        (() => {
          document.getElementById('btn-blade-close').click();
          document.querySelector('.pc-rail-btn[data-tab="compare"]').click();
        })()
        """)
        time.sleep(0.3)
        compare_res = cdp.eval_js("""
        (() => {
          const jumpBtn = document.querySelector('#compare-list .compare-row [data-jump-mood="culture"]');
          jumpBtn.click();
          return {
            activePreset: window.__walklistDebug.STATE.activePreset,
            selectedId: window.__walklistDebug.STATE.selectedId,
            bladeHidden: document.getElementById('pc-detail-blade').hidden
          };
        })()
        """)
        assert compare_res["activePreset"] == "culture", f"Preset did not switch: {compare_res}"
        assert compare_res["selectedId"] is None and compare_res["bladeHidden"], f"moodJump hijacked into detail: {compare_res}"
        print("[PASS] Compare tab moodJump switches preset cleanly without hijacking into detail view")

        # Check C: DataLab 6 vs 12 Seoul streets toggle + ARIA tablist attributes
        dl_counts = cdp.eval_js("""
        (async () => {
          const dlTab = document.getElementById('compare-tab-datalab');
          dlTab.click();
          await new Promise(r => setTimeout(r, 250));
          const featuredCount = document.querySelectorAll('#compare-list .datalab-card').length;
          const labelledBy = document.getElementById('compare-list').getAttribute('aria-labelledby');
          document.querySelector('[data-dl-scope="all"]').click();
          await new Promise(r => setTimeout(r, 250));
          const allCount = document.querySelectorAll('#compare-list .datalab-card').length;
          return { featuredCount, allCount, labelledBy, tabSelected: dlTab.getAttribute('aria-selected') };
        })()
        """)
        assert dl_counts["featuredCount"] == 6 and dl_counts["allCount"] == 12, f"DataLab counts mismatch: {dl_counts}"
        assert dl_counts["labelledBy"] == "compare-tab-datalab" and dl_counts["tabSelected"] == "true", f"ARIA tab sync failed: {dl_counts}"
        print("[PASS] DataLab verified Seoul benchmark renders both 6 featured and all 12 streets + ARIA tabpanel sync")

        # Check D: List -> Map hover sync
        cdp.eval_js("document.querySelector('.pc-rail-btn[data-tab=\"list\"]').click();")
        time.sleep(0.2)
        hover_res = cdp.eval_js("""
        (() => {
          const firstRow = document.querySelector('#street-list .street-row');
          const id = firstRow.dataset.id;
          firstRow.dispatchEvent(new PointerEvent('pointerover', { bubbles: true, pointerType: 'mouse' }));
          const hoveredId = window.__walklistDebug.STATE.hoveredId;
          const pinHovered = Boolean(document.querySelector(`.walk-pin-marker[data-street-id="${id}"].is-hovered`));
          document.getElementById('street-list').dispatchEvent(new PointerEvent('pointerleave', { bubbles: false, pointerType: 'mouse' }));
          return { id, hoveredId, pinHovered, clearedId: window.__walklistDebug.STATE.hoveredId };
        })()
        """)
        assert hover_res["hoveredId"] == hover_res["id"] and hover_res["pinHovered"], f"Hover sync failed: {hover_res}"
        assert hover_res["clearedId"] is None, f"Hover clear failed: {hover_res}"
        print("[PASS] Bidirectional PC List <-> Map hover highlight verified")

        # Check E: IME-safe Enter guard & Cross-region search jump ("송도" while in Seoul -> Incheon)
        ime_and_jump = cdp.eval_js("""
        (async () => {
          const inp = document.getElementById('pc-street-search');
          inp.value = '송도';
          inp.dispatchEvent(new Event('input', { bubbles: true }));
          // Simulate IME composing Enter (keyCode 229) -> MUST NOT trigger cross-region jump
          const imeEv = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true });
          Object.defineProperty(imeEv, 'keyCode', { get: () => 229 });
          inp.dispatchEvent(imeEv);
          const regionDuringIme = window.__walklistDebug.STATE.currentRegion;

          // Now simulate real confirmed Enter -> MUST jump to Incheon Songdo Central Park
          const realEv = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true });
          inp.dispatchEvent(realEv);
          await new Promise(r => setTimeout(r, 700));
          return {
            regionDuringIme,
            regionAfterEnter: window.__walklistDebug.STATE.currentRegion,
            selectedAfterEnter: window.__walklistDebug.STATE.selectedId
          };
        })()
        """)
        assert ime_and_jump["regionDuringIme"] == "seoul", f"IME keyCode 229 was not blocked: {ime_and_jump}"
        assert ime_and_jump["regionAfterEnter"] == "incheon" and "songdo" in (ime_and_jump["selectedAfterEnter"] or ""), f"Cross-region search jump failed: {ime_and_jump}"
        print("[PASS] Korean IME-safe Enter guard + cross-region search jump ('송도' -> 인천) verified")

        # Check F: Formula modal smooth open & close
        modal_res = cdp.eval_js("""
        (async () => {
          document.querySelector('.pc-rail-btn[data-tab="formula"]').click();
          await new Promise(r => setTimeout(r, 550));
          const modal = document.getElementById('formula-modal');
          const openOpacity = getComputedStyle(modal).opacity;
          document.getElementById('btn-close-formula').click();
          await new Promise(r => setTimeout(r, 450));
          return { openOpacity, isOpenAfterClose: modal.open };
        })()
        """)
        assert float(modal_res["openOpacity"]) > 0.95 and not modal_res["isOpenAfterClose"], f"Modal open/close failed: {modal_res}"
        print("[PASS] <dialog> top-layer entry & exit animation verified")

        # Check G: Mathematical pin-to-polygon lock, mouse-wheel zoom stability & zero orphan TOP-5 polygons
        scratch_dir = Path(r"C:\Users\jl_rb\.gemini\antigravity\brain\2861e10a-9f6b-408c-8384-06a90a4d574e\scratch")
        scratch_dir.mkdir(parents=True, exist_ok=True)

        def save_shot(name: str):
            shot = cdp.call("Page.captureScreenshot", {"format": "png"})
            out = scratch_dir / name
            out.write_bytes(base64.b64decode(shot["data"]))
            return out

        def audit_pin_lock(label: str, max_px: float = 2.5):
            res = cdp.eval_js("""
            (() => {
              const dbg = window.__walklistDebug;
              const map = dbg.STATE.map;
              const mapRect = map.getContainer().getBoundingClientRect();
              const featMap = new Map(dbg.STATE.currentGeojson.features.map(f => [f.properties.id, f.properties]));

              const markers = Array.from(document.querySelectorAll('.maplibregl-marker'));
              const badHosts = markers.filter(el => {
                const cs = getComputedStyle(el);
                const tp = (cs.transitionProperty || '').toLowerCase();
                return cs.position !== 'absolute' || tp.includes('transform') || tp === 'all';
              }).map(el => ({
                cls: el.className,
                position: getComputedStyle(el).position,
                transitionProperty: getComputedStyle(el).transitionProperty
              }));

              const pins = Array.from(document.querySelectorAll('.walk-pin-marker'));
              const drifts = pins.map(pin => {
                const id = pin.dataset.streetId;
                const p = featMap.get(id);
                const anchor = pin.dataset.anchor || 'bottom';
                const proj = map.project(p.center);
                const rect = pin.getBoundingClientRect();
                const isSelected = pin.classList.contains('selected');
                const tipX = (rect.left + rect.right) / 2;
                // Account for MapLibre offset [0, -6] / [0, 6] and subtle selected lift (3px)
                const selLift = isSelected ? (anchor === 'top' ? 3 : -3) : 0;
                const tipY = anchor === 'top' ? (rect.top - 6 - selLift) : (rect.bottom + 6 - selLift);
                const expX = mapRect.left + proj.x;
                const expY = mapRect.top + proj.y;
                return {
                  id,
                  name: p.street_name,
                  anchor,
                  isSelected,
                  dx: Number((tipX - expX).toFixed(2)),
                  dy: Number((tipY - expY).toFixed(2))
                };
              });

              const renderedIds = new Set(pins.map(p => p.dataset.streetId));
              const minorSrc = map.getSource('walklist-minor-source');
              const minorData = minorSrc?.serialize ? minorSrc.serialize().data : minorSrc?._data;
              const minorIds = new Set((minorData?.features || []).map(f => f.properties.id));
              const orphanTop5 = dbg.STATE.currentGeojson.features
                .filter(f => f.properties.is_top5 && !renderedIds.has(f.properties.id) && !minorIds.has(f.properties.id))
                .map(f => f.properties.street_name);

              return {
                markerCount: markers.length,
                pinCount: pins.length,
                visibleInMapCount: drifts.filter(d => {
                  const pin = pins.find(x => x.dataset.streetId === d.id);
                  const r = pin.getBoundingClientRect();
                  return r.right > mapRect.left && r.left < mapRect.right && r.bottom > mapRect.top && r.top < mapRect.bottom;
                }).length,
                badHosts,
                drifts,
                orphanTop5
              };
            })()
            """)
            assert res["pinCount"] >= 1 and res["visibleInMapCount"] >= 2, f"[{label}] Too few visible pins on map: {res}"
            assert not res["badHosts"], f"[{label}] Bad marker host CSS: {res['badHosts']}"
            assert not res["orphanTop5"], f"[{label}] Orphan unlabeled TOP-5 polygons: {res['orphanTop5']}"
            max_err = 0.0
            for d in res["drifts"]:
                err = max(abs(d["dx"]), abs(d["dy"]))
                max_err = max(max_err, err)
                assert abs(d["dx"]) <= max_px and abs(d["dy"]) <= max_px, (
                    f"[{label}] Pin drift exceeds {max_px}px: {d}"
                )
            print(f"[PASS] Pin-lock [{label}]: {res['visibleInMapCount']}/{res['pinCount']} visible pins locked (max error {max_err:.2f}px <= {max_px}px, 0 orphans)")

        def wheel_zoom(delta_y: float, steps: int = 3):
            for _ in range(steps):
                cdp.call("Input.dispatchMouseEvent", {
                    "type": "mouseWheel",
                    "x": 900,
                    "y": 450,
                    "deltaX": 0,
                    "deltaY": delta_y
                })
                time.sleep(0.12)
            time.sleep(0.75)

        # Reload clean Seoul state before Check G (no lingering search query / Incheon state from Check E)
        cdp.call("Page.navigate", {"url": BASE_URL})
        wait_map_ready(cdp)

        # Seoul desktop check (Gwanghwamun / Deoksugung / Cheonggyecheon)
        cdp.eval_js("""
        (() => {
          const dbg = window.__walklistDebug;
          if (dbg.STATE.selectedId) document.getElementById('btn-blade-close')?.click();
          dbg.STATE.map.jumpTo({ center: [126.983, 37.571], zoom: 14.3, padding: { top: 64, bottom: 32, left: 452, right: 56 } });
        })()
        """)
        time.sleep(1.2)
        audit_pin_lock("Seoul desktop base")
        save_shot("qa_seoul_fixed.png")
        wheel_zoom(-300, steps=2)
        audit_pin_lock("Seoul desktop wheel zoom-in")
        wheel_zoom(300, steps=2)
        audit_pin_lock("Seoul desktop wheel zoom-out")

        # Daegu desktop check (Kim Kwang-seok / Sincheon corridor)
        cdp.eval_js("""
        (async () => {
          const dbg = window.__walklistDebug;
          dbg.STATE.currentRegion = 'daegu';
          dbg.STATE.searchQuery = '';
          const sel = document.getElementById('pc-region-select');
          if (sel) sel.value = 'daegu';
          await dbg.loadRegionData('daegu', { autoFitMap: false });
          dbg.STATE.map.jumpTo({ center: [128.6065, 35.857], zoom: 14.4, padding: { top: 64, bottom: 32, left: 452, right: 56 } });
        })()
        """)
        time.sleep(1.2)
        audit_pin_lock("Daegu desktop base")
        save_shot("qa_daegu_fixed.png")
        wheel_zoom(-300, steps=2)
        audit_pin_lock("Daegu desktop wheel zoom-in")
        wheel_zoom(300, steps=2)
        audit_pin_lock("Daegu desktop wheel zoom-out")

        # Check H: '거리 알아보기' rename + dynamic weighted sub-score bars across presets (Seongsu)
        cdp.eval_js("""
        (async () => {
          const dbg = window.__walklistDebug;
          dbg.STATE.currentRegion = 'seoul';
          dbg.STATE.searchQuery = '';
          const sel = document.getElementById('pc-region-select');
          if (sel) sel.value = 'seoul';
          await dbg.loadRegionData('seoul', { autoFitMap: false });
          dbg.selectStreet('seoul_seongsu_yeonmu', false);
          dbg.applyPreferencePreset('healing', 'e2e');
        })()
        """)
        time.sleep(0.5)
        healing_info = cdp.eval_js("""
        (() => {
          const bladeTitle = document.querySelector('#pc-detail-blade .detail-top-title')?.textContent?.trim();
          const inlineTitle = document.querySelector('#panel-detail-view .detail-top-title')?.textContent?.trim();
          const hasOldReportText = document.body.textContent.includes('산책 평가 리포트');
          const rows = Array.from(document.querySelectorAll('#detail-content-blade .metric-bar-row')).map(row => {
            const sc = row.querySelector('.metric-bar-score');
            return {
              key: row.dataset.metricKey,
              contrib: Number(sc.dataset.contrib),
              budget: Number(sc.dataset.budget),
              hasKeyPill: Boolean(row.querySelector('.metric-key-pill'))
            };
          });
          // Scroll detail blade down slightly so metric bars & sum row are clearly centered in screenshot
          const body = document.getElementById('detail-content-blade');
          if (body) body.scrollTop = 260;
          return { bladeTitle, inlineTitle, hasOldReportText, rows, total: window.__walklistDebug.STATE.activePreset, sum: Number(rows.reduce((a, r) => a + r.contrib, 0).toFixed(1)) };
        })()
        """)
        assert healing_info["bladeTitle"] == "거리 알아보기" and healing_info["inlineTitle"] == "거리 알아보기", f"Rename mismatch: {healing_info}"
        assert not healing_info["hasOldReportText"], "Legacy '산책 평가 리포트' still present in DOM"
        assert healing_info["sum"] == 49.0, f"Seongsu healing sum != 49.0: {healing_info}"
        assert all(r["contrib"] <= r["budget"] for r in healing_info["rows"]), f"Healing contrib > budget: {healing_info}"
        time.sleep(0.3)
        save_shot("qa_detail_healing.png")

        cdp.eval_js("window.__walklistDebug.applyPreferencePreset('culture', 'e2e');")
        time.sleep(0.5)
        culture_info = cdp.eval_js("""
        (() => {
          const rows = Array.from(document.querySelectorAll('#detail-content-blade .metric-bar-row')).map(row => {
            const sc = row.querySelector('.metric-bar-score');
            return {
              key: row.dataset.metricKey,
              contrib: Number(sc.dataset.contrib),
              budget: Number(sc.dataset.budget),
              hasKeyPill: Boolean(row.querySelector('.metric-key-pill'))
            };
          });
          const body = document.getElementById('detail-content-blade');
          if (body) body.scrollTop = 260;
          return { rows, sum: Number(rows.reduce((a, r) => a + r.contrib, 0).toFixed(1)) };
        })()
        """)
        assert culture_info["sum"] == 76.0, f"Seongsu culture sum != 76.0: {culture_info}"
        assert all(r["contrib"] <= r["budget"] for r in culture_info["rows"]), f"Culture contrib > budget: {culture_info}"
        h_map = {r["key"]: r["contrib"] for r in healing_info["rows"]}
        c_map = {r["key"]: r["contrib"] for r in culture_info["rows"]}
        changed_keys = [k for k in h_map if h_map[k] != c_map[k]]
        assert len(changed_keys) == 4, f"Expected all 4 metric contributions to change, got {h_map} vs {c_map}"
        assert c_map["tra"] > h_map["tra"] and h_map["pop"] > c_map["pop"], f"Direction mismatch: {h_map} vs {c_map}"
        time.sleep(0.3)
        save_shot("qa_detail_culture.png")
        route_check = cdp.eval_js("""
        (() => {
          const map = window.__walklistDebug.STATE.map;
          const entry = document.querySelector('.walk-entry-marker');
          const host = entry?.closest('.maplibregl-marker');
          return {
            hasRouteSource: Boolean(map.getSource('walklist-route-source')),
            hasRouteLayer: Boolean(map.getLayer('walklist-selected-route')),
            hasHaloLayer: Boolean(map.getLayer('walklist-selected-route-halo')),
            entryText: entry?.textContent?.trim() || null,
            entryHostPos: host ? getComputedStyle(host).position : null
          };
        })()
        """)
        assert not route_check["hasRouteSource"] and not route_check["hasRouteLayer"] and not route_check["hasHaloLayer"], f"Dashed route still exists: {route_check}"
        assert route_check["entryText"] == "출발" and route_check["entryHostPos"] == "absolute", f"Entry marker broken: {route_check}"
        print(f"[PASS] '거리 알아보기' rename + dynamic weighted bars verified (healing 49={h_map} -> culture 76={c_map})")
        print("[PASS] Dashed route line removed cleanly; '출발' entry marker remains locked")

        # Check I: Zero external lucide CDN, inline SVG icons rendered, polygon glow layer, zero desktop JS errors
        perf_desktop = cdp.eval_js("""
        (() => {
          const map = window.__walklistDebug.STATE.map;
          return {
            hasLucideCdn: Boolean(document.querySelector('script[src*="lucide"]')),
            unconvertedIcons: document.querySelectorAll('i[data-lucide]').length,
            renderedSvgs: document.querySelectorAll('svg[data-lucide]').length,
            hasGlowLayer: Boolean(map.getLayer('walklist-polygons-glow')),
            errors: window.__e2eErrors || []
          };
        })()
        """)
        assert not perf_desktop["hasLucideCdn"], f"External lucide script still present: {perf_desktop}"
        assert perf_desktop["unconvertedIcons"] == 0 and perf_desktop["renderedSvgs"] >= 15, f"Inline SVG icon check failed: {perf_desktop}"
        assert perf_desktop["hasGlowLayer"], f"Missing walklist-polygons-glow layer: {perf_desktop}"
        assert not perf_desktop["errors"], f"Desktop uncaught JS errors: {perf_desktop['errors']}"
        print(f"[PASS] Inline SVG icons ({perf_desktop['renderedSvgs']} SVGs, 0 CDN) + glow layer + 0 desktop JS errors")

        # 2. Mobile checks (390x844): pin-lock + sheet toggle icon flip + Layer-OFF toast vs banner zero overlap & zero clipping
        set_viewport(cdp, 390, 844, mobile=True, dpr=2.0)
        cdp.call("Page.navigate", {"url": BASE_URL})
        wait_map_ready(cdp)
        audit_pin_lock("Seoul mobile base")

        mob_icon_flip = cdp.eval_js("""
        (() => {
          const dbg = window.__walklistDebug;
          dbg.setSheetSnap('peek');
          const peekSvg = document.querySelector('#btn-sheet-toggle svg[data-lucide]');
          const peekIcon = peekSvg?.getAttribute('data-lucide');
          const peekChildren = peekSvg?.children?.length || 0;
          dbg.setSheetSnap('half');
          const halfSvg = document.querySelector('#btn-sheet-toggle svg[data-lucide]');
          const halfIcon = halfSvg?.getAttribute('data-lucide');
          const halfChildren = halfSvg?.children?.length || 0;
          return { peekIcon, peekChildren, halfIcon, halfChildren };
        })()
        """)
        assert mob_icon_flip["peekIcon"] == "list" and mob_icon_flip["peekChildren"] > 0, f"Peek icon flip failed: {mob_icon_flip}"
        assert mob_icon_flip["halfIcon"] == "map" and mob_icon_flip["halfChildren"] > 0, f"Half icon flip failed: {mob_icon_flip}"
        print("[PASS] Mobile bottom-sheet toggle inline SVG switches 'list' <-> 'map' cleanly")

        mob_off = cdp.eval_js("""
        (async () => {
          window.__walklistDebug.toggleWalkLayer();
          await new Promise(r => setTimeout(r, 350));
          const toast = document.getElementById('walklist-toast').getBoundingClientRect();
          const banner = document.getElementById('layer-off-banner').getBoundingClientRect();
          const panel = document.getElementById('main-panel').getBoundingClientRect();
          return {
            toast: { left: toast.left, top: toast.top, right: toast.right, bottom: toast.bottom },
            banner: { left: banner.left, top: banner.top, right: banner.right, bottom: banner.bottom },
            panel: { left: panel.left, top: panel.top, right: panel.right, bottom: panel.bottom },
            errors: window.__e2eErrors || []
          };
        })()
        """)
        assert not rects_overlap(mob_off["toast"], mob_off["banner"]), f"Mobile toast overlaps layer-off banner: {mob_off}"
        assert mob_off["banner"]["bottom"] <= mob_off["panel"]["bottom"] + 1, f"Mobile layer-off banner clipped by sheet: {mob_off}"
        assert not mob_off["errors"], f"Mobile uncaught JS errors: {mob_off['errors']}"
        print("[PASS] Mobile layer-off toast and standby banner have zero overlap, zero clipping, and 0 JS errors")

    finally:
        cdp.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main():
    started_server = None
    if not is_port_open(8090):
        started_server = subprocess.Popen(
            [sys.executable, str(WEB_ROOT / "tools" / "server.py"), "8090"],
            cwd=str(WEB_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(30):
            if is_port_open(8090):
                break
            time.sleep(0.2)
        assert is_port_open(8090), "Local server failed to bind port 8090"
    try:
        run_checks()
        print("[ALL E2E CHECKS PASSED]")
    finally:
        if started_server:
            started_server.terminate()
            try:
                started_server.wait(timeout=5)
            except Exception:
                started_server.kill()


if __name__ == "__main__":
    main()
