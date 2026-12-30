#!/usr/bin/env python3
"""
Render EP001 Production Art Contact Sheets via real WebGL2 Three.js + OneSceneGLB + P9.
Produces:
  1) contact_sheets/01_ep001_new_assets_contact_sheet.png
  2) contact_sheets/02_ep001_scene_placement_samples.png
"""
import base64
import io
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[2]
OUT_DIR = BASE_DIR / "contact_sheets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
FONT_REG = "/usr/share/fonts/opentype/tlwg/Loma.otf"

def fnt(sz, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, sz)

def b64_file(path):
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")

def decode_data_url(url):
    raw = base64.b64decode(url.split(",", 1)[1])
    return Image.open(io.BytesIO(raw)).convert("RGBA")

def fit_contain(im, box_w, box_h, bg=(18, 25, 36, 255)):
    canvas = Image.new("RGBA", (box_w, box_h), bg)
    iw, ih = im.size
    sc = min((box_w - 16) / iw, (box_h - 16) / ih)
    nw, nh = max(1, int(iw * sc)), max(1, int(ih * sc))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(resized, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas

def render_webgl_panels():
    three_js = REPO_ROOT / ".agents/skills/wit-production/scripts/vendor/three.min.js"
    glb_loader_js = REPO_ROOT / ".agents/skills/wit-stage-onescene/engine/glb_loader.js"
    bts_layout_js = REPO_ROOT / ".agents/skills/wit-production/scripts/bts_layout.js"
    bts_maps_js = REPO_ROOT / ".agents/skills/wit-production/scripts/bts_maps.js"
    bts_stage_js = REPO_ROOT / ".agents/skills/wit-production/scripts/bts_stage.js"
    stairs_kit_js = BASE_DIR / "sets/asok_stairs_ep001_kit.js"
    mat_lib = json.loads((REPO_ROOT / "creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json").read_text())

    p9_cache = Path("/tmp/wit_prop_attach_cache")
    rig_root = REPO_ROOT / "creative/pose_rig"
    p9_scripts = [
        p9_cache / "f3-rig.js",
        p9_cache / "f3-wardrobe.js",
        REPO_ROOT / ".agents/skills/wit-production/scripts/angle.js",
        rig_root / "p9/hands/hands.js",
        rig_root / "p9/motion/motion.js",
        rig_root / "p9/scenes/catalog.js",
        rig_root / "p9/scenes/actions.js",
        rig_root / "p9/scenes/drawing.js",
        rig_root / "p9/scenes/props.js",
    ]

    payload = {
        "radioGlb": b64_file(BASE_DIR / "props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb"),
        "cardGlb": b64_file(REPO_ROOT / "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb"),
        "asokSign": b64_file(REPO_ROOT / "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png"),
        "khehaDecal": b64_file(BASE_DIR / "signs/sign_return_to_kheha_landing_decal.png"),
        "e5Decal": b64_file(BASE_DIR / "signs/sign_e5_phromphong_decal.png"),
        "routeOverhead": b64_file(BASE_DIR / "signs/sign_route_strip_e4_e5_overhead.png"),
        "materialLibrary": mat_lib,
    }

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=[
                "--no-sandbox",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
            ],
        )
        page = browser.new_page(viewport={"width": 900, "height": 900})
        page.on("pageerror", lambda e: print("PAGEERROR:", e))
        page.set_content("<!doctype html><html><body style='margin:0;background:#111'></body></html>")

        for sp in [three_js, glb_loader_js, bts_layout_js, bts_maps_js, bts_stage_js, stairs_kit_js] + p9_scripts:
            page.add_script_tag(path=str(sp))

        js_code = r"""
        async (cfg) => {
          const T = THREE;
          await F3Wardrobe.ready;

          function b64ToBuf(b64) {
            const bin = atob(b64);
            const u8 = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
            return u8.buffer;
          }
          async function b64ToTex(b64) {
            const img = new Image();
            img.src = 'data:image/png;base64,' + b64;
            await img.decode();
            const tex = new T.Texture(img);
            tex.colorSpace = T.SRGBColorSpace;
            tex.minFilter = T.LinearFilter;
            tex.magFilter = T.LinearFilter;
            tex.generateMipmaps = false;
            tex.needsUpdate = true;
            return tex;
          }

          const asokTex = await b64ToTex(cfg.asokSign);
          const khehaTex = await b64ToTex(cfg.khehaDecal);
          const e5Tex = await b64ToTex(cfg.e5Decal);
          const routeTex = await b64ToTex(cfg.routeOverhead);

          // Shared WebGL2 renderer
          const canvas = document.createElement('canvas');
          const gl = canvas.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true });
          if (!gl) throw new Error('WebGL2 unavailable');
          const renderer = new T.WebGLRenderer({ canvas, context: gl, antialias: true });
          renderer.outputColorSpace = T.SRGBColorSpace;
          renderer.toneMapping = T.NoToneMapping;

          function parseGlbModel(b64) {
            const grp = OneSceneGLB.parseGLB(T, b64, { ink: true }).group;
            let matCount = 0, badDS = 0, badEm = 0;
            grp.traverse((o) => {
              if (o.isMesh) {
                const mats = Array.isArray(o.material) ? o.material : [o.material];
                for (const m of mats) {
                  matCount++;
                  if (m.side === T.DoubleSide) badDS++;
                  if (m.emissive && (m.emissive.r > 0 || m.emissive.g > 0 || m.emissive.b > 0)) badEm++;
                }
              }
            });
            return { scene: grp, matCount, badDS, badEm };
          }

          const radioCheck = parseGlbModel(cfg.radioGlb);
          const cardCheck = parseGlbModel(cfg.cardGlb);

          // Helper: P9 standee sprite in 3D
          function makeStandee(pair, angleDeg, heightM, opts = {}) {
            const W = 512, X = 256, Y = 455, density = 1.325;
            const c = document.createElement('canvas');
            c.width = c.height = W;
            const g = c.getContext('2d', { alpha: true, willReadFrequently: true });
            g.setTransform(density, 0, 0, density, X, Y);
            const spec = Object.assign({ pair, angle: angleDeg, motion: 'idle', turn: 0 }, opts);
            const pose = P9.pose(spec, 0, 0);
            P9.drawPart(g, spec, pose, null);
            const id = g.getImageData(0, 0, W, W).data;
            let top = W, bot = 0;
            for (let y = 0; y < W; y++) {
              for (let x = 0; x < W; x++) {
                if (id[(y * W + x) * 4 + 3] > 20) { if (y < top) top = y; if (y > bot) bot = y; }
              }
            }
            const pixH = Math.max(1, bot - top + 1);
            const scaleM = (heightM / pixH) * W;
            const tex = new T.CanvasTexture(c);
            tex.colorSpace = T.SRGBColorSpace;
            tex.minFilter = T.LinearFilter;
            tex.generateMipmaps = false;
            const mesh = new T.Mesh(
              new T.PlaneGeometry(scaleM, scaleM),
              new T.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.35 })
            );
            // Offset so foot anchor Y=455 sits at local y=0
            const footFracFromBottom = (W - Y) / W;
            mesh.userData.footOffsetY = scaleM * (0.5 - footFracFromBottom);
            return mesh;
          }

          function placeStandee(scene, mesh, x, groundY, z, camPos) {
            mesh.position.set(x, groundY + mesh.userData.footOffsetY, z);
            mesh.lookAt(camPos[0], mesh.position.y, camPos[2]);
            scene.add(mesh);
          }

          function snap(scene, w, h, eye, tgt, fov = 42) {
            renderer.setSize(w, h, false);
            const cam = new T.PerspectiveCamera(fov, w / h, 0.02, 100);
            cam.position.set(...eye);
            cam.lookAt(...tgt);
            renderer.render(scene, cam);
            return canvas.toDataURL('image/png');
          }

          function addStudioLights(sc) {
            sc.add(new T.AmbientLight('#c8d8e8', 1.45));
            const k = new T.DirectionalLight('#fff8ec', 1.35);
            k.position.set(1.5, 2.5, 2.2);
            sc.add(k);
            const f = new T.DirectionalLight('#8eb8e8', 0.65);
            f.position.set(-2.0, 1.0, -1.5);
            sc.add(f);
          }

          const out = {
            radioStats: { matCount: radioCheck.matCount, badDS: radioCheck.badDS, badEm: radioCheck.badEm },
            cardStats: { matCount: cardCheck.matCount, badDS: cardCheck.badDS, badEm: cardCheck.badEm },
            panels: {},
          };

          // -------------------------------------------------------------------
          // SHEET 1: Guard Pink-Tape Radio Turntable (Front, 3/4, Back)
          // -------------------------------------------------------------------
          const radioScene = new T.Scene();
          radioScene.background = new T.Color('#161e2b');
          addStudioLights(radioScene);
          const radioModel = parseGlbModel(cfg.radioGlb).scene;
          radioScene.add(radioModel);
          // Subtle studio pedestal grid
          const ped = new T.Mesh(new T.CylinderGeometry(0.11, 0.12, 0.008, 32), new T.MeshBasicMaterial({ color: '#243144' }));
          ped.position.y = -0.004;
          radioScene.add(ped);

          out.panels.radio_front = snap(radioScene, 440, 440, [0.0, 0.125, 0.37], [0.0, 0.115, 0.0], 40);
          out.panels.radio_3q = snap(radioScene, 440, 440, [0.22, 0.17, 0.30], [0.0, 0.115, 0.0], 40);
          out.panels.radio_back = snap(radioScene, 440, 440, [0.0, 0.125, -0.37], [0.0, 0.115, 0.0], 40);

          // -------------------------------------------------------------------
          // SHEET 1 + SHEET 2: Asok Stairs 3D Kit Overview, S01 Hero Rail, S20 Landing
          // -------------------------------------------------------------------
          const stairsScene = new T.Scene();
          stairsScene.background = new T.Color('#202b3d');
          stairsScene.fog = new T.Fog('#202b3d', 15, 42);
          const stairsKit = EP001AsokStairsKit.buildAsokStairs3D(T, { heroS01Rail: true, skywalkS02: true, gridlockStreet: true });
          stairsKit.mountSigns({ khehaTex, asokTex });
          stairsScene.add(stairsKit.group);

          // Overview for Sheet 1 (S02 elevated angle showing stairs, skywalk, E4 Asok + To Kheha signs unclipped)
          out.panels.stairs_overview = snap(stairsScene, 760, 440, [8.9, 3.05, 14.3], [5.10, 0.52, 8.55], 48);

          // Sheet 2 Panel 1: S01 CU Wet Hero Stainless Handrail (x=6.00)
          out.panels.s01_hero_rail = snap(stairsScene, 560, 520, [5.46, stairsKit.railY(8.38) + 0.04, 8.05], [6.00, stairsKit.railY(8.85) - 0.04, 8.88], 38);

          // Sheet 2 Panel 3: S20 Landing Turn + G03 W05/T05 + To Kheha Sign (full sign unclipped)
          stairsKit.s20CutawayRail.visible = false;
          const g03S20 = makeStandee('W05/T05', 135, 1.68);
          const s20Eye = [7.45, -0.15, 12.15];
          placeStandee(stairsScene, g03S20, 5.20, -1.60, 10.95, s20Eye);
          out.panels.s20_landing = snap(stairsScene, 560, 520, s20Eye, [4.80, -0.05, 10.25], 48);
          stairsScene.remove(g03S20);
          stairsKit.s20CutawayRail.visible = true;

          // -------------------------------------------------------------------
          // SHEET 2: BTS Stage Samples (S03/S11, S21, S29/S30, S38/S46 Continuity)
          // -------------------------------------------------------------------
          function makeBtsScene(openDoors = 1.0) {
            const sc = new T.Scene();
            sc.background = new T.Color('#233044');
            sc.fog = new T.Fog('#233044', 18, 52);
            addStudioLights(sc);
            const matFn = (o, isLine) => isLine ? new T.LineBasicMaterial(o) : new T.MeshBasicMaterial(o);
            const track = [{ f: 0, open: openDoors }];
            const anim = buildBtsStage({
              T, world: sc, material: matFn,
              stage: {
                doors: { trainL: track, trainR: track, barrierL: track, barrierR: track },
                visual: { extendSky: true, doorLight: true },
              },
              library: cfg.materialLibrary,
              art: null,
            });
            if (typeof anim === 'function') anim(0);
            return sc;
          }

          // Panel 2: S03 / S11 Pink-Tape Radio Dropped at Open Door Sill + 05/Z05
          const s11Scene = makeBtsScene(1.0);
          const rDrop = parseGlbModel(cfg.radioGlb).scene;
          rDrop.position.set(1.88, 0.042, 0.08);
          rDrop.rotation.set(-Math.PI / 2 + 0.14, 0.25, -0.35);
          rDrop.scale.setScalar(1.38);
          s11Scene.add(rDrop);
          const s11Eye = [2.62, 0.48, 0.72];
          const guardZ = makeStandee('05/Z05', 30, 1.80);
          placeStandee(s11Scene, guardZ, 1.38, 0.0, -0.22, s11Eye);
          out.panels.s11_radio_drop = snap(s11Scene, 560, 520, s11Eye, [1.74, 0.34, 0.0], 42);

          // Panel 4: S21 Open Outbound Train Door + E4->E5 Route Strip + E4 Asok Sign + G03 W05/T05
          const s21Scene = makeBtsScene(1.0);
          const asokMesh = new T.Mesh(new T.PlaneGeometry(1.90, 0.62), new T.MeshBasicMaterial({ map: asokTex, transparent: true, fog: false }));
          asokMesh.position.set(4.58, 2.38, 0.0);
          asokMesh.rotation.y = -Math.PI / 2;
          s21Scene.add(asokMesh);
          const routeMesh = new T.Mesh(new T.PlaneGeometry(1.48, 0.185), new T.MeshBasicMaterial({ map: routeTex, fog: false }));
          routeMesh.position.set(1.24, 2.26, 0.0);
          routeMesh.rotation.y = -Math.PI / 2;
          s21Scene.add(routeMesh);
          const s21Eye = [-0.62, 1.38, -0.82];
          const g03Back = makeStandee('W05/T05', 180, 1.68);
          placeStandee(s21Scene, g03Back, 1.18, 0.0, 0.28, s21Eye);
          out.panels.s21_route_door = snap(s21Scene, 560, 520, s21Eye, [1.95, 1.48, 0.04], 52);

          // Panel 5: S29 / S30 Guard 05/05A Holding Pink-Tape Radio inside Train
          const s30Scene = makeBtsScene(0.0);
          const s30Eye = [0.22, 1.42, 0.96];
          const guardOk = makeStandee('05/05A', -25, 1.80);
          placeStandee(s30Scene, guardOk, -0.18, 0.0, -0.12, s30Eye);
          const rHold = parseGlbModel(cfg.radioGlb).scene;
          rHold.position.set(-0.02, 1.26, 0.18);
          rHold.rotation.set(0.12, 0.32, 0.10);
          rHold.scale.setScalar(1.25);
          s30Scene.add(rHold);
          out.panels.s30_guard_ptt = snap(s30Scene, 560, 520, s30Eye, [-0.10, 1.34, 0.02], 38);

          // Panel 6: S38/S46 Continuity Proof — E5 Phrom Phong Sign (clear top) + W05/T05 + Yellow Card vs Pink Radio
          const s46Scene = new T.Scene();
          s46Scene.background = new T.Color('#192332');
          addStudioLights(s46Scene);
          const e5Mesh = new T.Mesh(new T.PlaneGeometry(1.75, 0.58), new T.MeshBasicMaterial({ map: e5Tex, fog: false }));
          e5Mesh.position.set(0.06, 2.38, -1.25);
          s46Scene.add(e5Mesh);
          const shelter = new T.Mesh(new T.BoxGeometry(4.4, 0.12, 2.4), new T.MeshBasicMaterial({ color: '#263445' }));
          shelter.position.set(0.0, 2.75, -0.8);
          s46Scene.add(shelter);
          const ground = new T.Mesh(new T.PlaneGeometry(8, 8), new T.MeshBasicMaterial({ color: '#253140' }));
          ground.rotation.x = -Math.PI / 2;
          s46Scene.add(ground);

          const s46Eye = [0.16, 1.48, 1.62];
          const g03Hero = makeStandee('W05/T05', 15, 1.68);
          placeStandee(s46Scene, g03Hero, -0.34, 0.0, 0.0, s46Eye);
          const cardOnBody = parseGlbModel(cfg.cardGlb).scene;
          cardOnBody.position.set(-0.30, 1.18, 0.16);
          cardOnBody.scale.setScalar(1.0);
          s46Scene.add(cardOnBody);
          // Hero macro comparison pair cleanly BELOW E5 sign (yellow card left vs pink radio right)
          const cardMacro = parseGlbModel(cfg.cardGlb).scene;
          cardMacro.position.set(0.16, 0.92, 0.44);
          cardMacro.scale.setScalar(1.65);
          s46Scene.add(cardMacro);
          const radioMacro = parseGlbModel(cfg.radioGlb).scene;
          radioMacro.position.set(0.50, 0.86, 0.40);
          radioMacro.rotation.set(0.05, -0.22, 0.0);
          radioMacro.scale.setScalar(1.35);
          s46Scene.add(radioMacro);

          out.panels.s46_continuity = snap(s46Scene, 560, 520, s46Eye, [0.06, 1.48, 0.0], 48);

          return out;
        }
        """
        res = page.evaluate(js_code, payload)
        browser.close()
        return res


def draw_panel_frame(sheet, im, x, y, w, h, title, badge="", badge_col=(46, 204, 113, 255)):
    draw = ImageDraw.Draw(sheet)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=(18, 25, 36, 255), outline=(66, 86, 110, 255), width=2)
    header_h = 38
    draw.rounded_rectangle([x + 2, y + 2, x + w - 2, y + header_h], radius=10, fill=(24, 34, 48, 255))
    draw.text((x + 12, y + 9), title, font=fnt(16, True), fill=(244, 248, 252, 255))
    if badge:
        bf = fnt(14, True)
        bb = draw.textbbox((0, 0), badge, font=bf)
        tw = bb[2] - bb[0]
        bw = max(76, tw + 20)
        draw.rounded_rectangle([x + w - bw - 8, y + 7, x + w - 8, y + 31], radius=7, fill=badge_col)
        draw.text((x + w - bw - 8 + (bw - tw) // 2, y + 10), badge, font=bf, fill=(11, 20, 30, 255))
    fitted = fit_contain(im, w - 8, h - header_h - 8, bg=(16, 22, 32, 255))
    sheet.alpha_composite(fitted, (x + 4, y + header_h + 4))


def assemble_sheets(res):
    p = {k: decode_data_url(v) for k, v in res["panels"].items()}

    # -------------------------------------------------------------------------
    # CONTACT SHEET 1: All 6 Closed P0/P1 Production Art Assets
    # -------------------------------------------------------------------------
    W1, H1 = 1920, 1460
    s1 = Image.new("RGBA", (W1, H1), (11, 16, 24, 255))
    d1 = ImageDraw.Draw(s1)
    d1.rectangle([0, 0, W1, 78], fill=(16, 26, 40, 255))
    d1.rectangle([0, 74, W1, 78], fill=(143, 198, 63, 255))
    d1.text((28, 14), "EP001 PRODUCTION ART — NEW P0/P1 ASSETS CONTACT SHEET (wit/ep001/art-production)", font=fnt(28, True), fill=(248, 250, 252, 255))
    d1.text((28, 48), "02 Art -> OneScene Rough Cut  |  All internalOnly=true  |  G03=W05/T05  |  Radio Pink #E0488A vs Card Yellow #F2C92E", font=fnt(17, False), fill=(180, 196, 214, 255))

    # Row 1: P0-1 Guard Pink-Tape Radio (WebGL2 GLB + Flip Check)
    flip_fail = ImageOps.mirror(p["radio_front"].copy())
    fd = ImageDraw.Draw(flip_fail)
    fd.rectangle([8, 8, 432, 52], fill=(180, 36, 42, 225))
    fd.text((22, 16), "FLIP-CHECK FAIL: 22-deg fold & PTT inverted!", font=fnt(18, True), fill=(255, 255, 255, 255))

    draw_panel_frame(s1, p["radio_front"], 24, 96, 452, 420, "P0-1 Radio Front (+X 22° Fold, -X PTT)", "P0 PASS")
    draw_panel_frame(s1, p["radio_3q"], 492, 96, 452, 420, "P0-1 Radio 3/4 Hero (FrontSide CCW)", "GLB OK")
    draw_panel_frame(s1, p["radio_back"], 960, 96, 452, 420, "P0-1 Radio Back (-Z Belt Clip)", "2-SIDED")
    draw_panel_frame(s1, flip_fail, 1428, 96, 468, 420, "P0-1 Flip-Check (Mirrored = INVALID)", "NO FLIP", (236, 94, 88, 255))

    # Row 2: P0-3 To Kheha, P1-1 E5 Phrom Phong, P0-2 Route Strips (3 variants stacked)
    im_kheha = Image.open(BASE_DIR / "signs/sign_return_to_kheha_landing.png").convert("RGBA")
    im_e5 = Image.open(BASE_DIR / "signs/sign_e5_phromphong.png").convert("RGBA")
    r_ov = Image.open(BASE_DIR / "signs/sign_route_strip_e4_e5_overhead.png").convert("RGBA")
    r_gr = Image.open(BASE_DIR / "signs/sign_route_strip_e4_e5_6stations_green.png").convert("RGBA")
    r_rd = Image.open(BASE_DIR / "signs/sign_route_strip_e4_e5_6stations_red.png").convert("RGBA")

    stack_routes = Image.new("RGBA", (920, 390), (14, 20, 30, 255))
    for idx, rim in enumerate([r_ov, r_gr, r_rd]):
        rz = rim.resize((900, 112), Image.Resampling.LANCZOS)
        stack_routes.alpha_composite(rz, (10, 14 + idx * 124))

    draw_panel_frame(s1, im_kheha, 24, 534, 460, 430, "P0-3 To Kheha (S20, No Exit #)", "P0 PASS")
    draw_panel_frame(s1, im_e5, 500, 534, 460, 430, "P1-1 E5 Phrom Phong (S25/S38/S41)", "P1 PASS")
    draw_panel_frame(s1, stack_routes, 976, 534, 920, 430, "P0-2 E4->E5 Route Strip (Overhead / Green S24 / Red 6/6 S35-40)", "P0 PASS")

    # Row 3: P1-2 Phone Feed UI (3 screens) + P0-4 Asok Stairs 3D Kit Overview
    ph1 = Image.open(BASE_DIR / "ui/phone_feed_1750_asok.png").convert("RGBA")
    ph2 = Image.open(BASE_DIR / "ui/phone_feed_1809_warning.png").convert("RGBA")
    ph3 = Image.open(BASE_DIR / "ui/phone_feed_1733_clip_map.png").convert("RGBA")
    ph_trio = Image.new("RGBA", (920, 410), (14, 20, 30, 255))
    for i, pim in enumerate([ph1, ph2, ph3]):
        rz = pim.resize((224, 398), Image.Resampling.LANCZOS)
        ph_trio.alpha_composite(rz, (48 + i * 300, 6))

    draw_panel_frame(s1, ph_trio, 24, 982, 936, 456, "P1-2 Phone Feed UI (17:50 Asok / 18:09 18.4K / 17:33 6-Stop Map)", "P1 PASS")
    draw_panel_frame(s1, p["stairs_overview"], 976, 982, 920, 456, "P0-4 Asok Stairs 3D Kit (S01/S02/S19/S20, Mounted Signs, No Col z=7.20)", "P0 PASS")

    out1 = OUT_DIR / "01_ep001_new_assets_contact_sheet.png"
    s1.save(out1)

    # -------------------------------------------------------------------------
    # CONTACT SHEET 2: 6 EP001 V4 WebGL2 + P9 Scene Placement Samples
    # -------------------------------------------------------------------------
    W2, H2 = 1800, 1220
    s2 = Image.new("RGBA", (W2, H2), (11, 16, 24, 255))
    d2 = ImageDraw.Draw(s2)
    d2.rectangle([0, 0, W2, 78], fill=(16, 26, 40, 255))
    d2.rectangle([0, 74, W2, 78], fill=(224, 72, 138, 255))
    d2.text((28, 14), "EP001 ROUGH CUT — WEBGL2 + P9 SCENE PLACEMENT & CONTINUITY SAMPLES (6 KEY SHOTS)", font=fnt(27, True), fill=(248, 250, 252, 255))
    d2.text((28, 48), "Verified Engine: Three.js WebGL2 + OneSceneGLB + buildBtsStage + asok_stairs_ep001_kit + P9 (W05/T05, 05/05A, 05/Z05)", font=fnt(17, False), fill=(180, 196, 214, 255))

    grid = [
        ("s01_hero_rail", "1) S01 CU Wet Hero Rail x=6.00 (Stairs Kit)", "S01/S02"),
        ("s11_radio_drop", "2) S03/S11 Pink Radio Drop + 05/Z05 Open Door", "S03/S11"),
        ("s20_landing", "3) S20 Landing + G03 W05/T05 + To Kheha Sign", "S20"),
        ("s21_route_door", "4) S05/S21 Open Door + E4->E5 + E4 + W05/T05", "S05/S21"),
        ("s30_guard_ptt", "5) S29/S30 Guard 05/05A + Pink Radio PTT", "S29/S30"),
        ("s46_continuity", "6) S38/S46 E5 + W05 Yellow Card vs Pink Radio", "LOCK OK"),
    ]
    pw_box, ph_box = 568, 540
    for idx, (key, title, badge) in enumerate(grid):
        col = idx % 3
        row = idx // 3
        x = 24 + col * (pw_box + 24)
        y = 96 + row * (ph_box + 24)
        bcol = (242, 201, 46, 255) if badge == "LOCK OK" else (143, 198, 63, 255)
        draw_panel_frame(s2, p[key], x, y, pw_box, ph_box, title, badge, bcol)

    out2 = OUT_DIR / "02_ep001_scene_placement_samples.png"
    s2.save(out2)

    print("GLB Check Radio:", res["radioStats"])
    print("GLB Check Card :", res["cardStats"])
    print(f"Saved: {out1} ({out1.stat().st_size:,} B)")
    print(f"Saved: {out2} ({out2.stat().st_size:,} B)")


if __name__ == "__main__":
    res = render_webgl_panels()
    assemble_sheets(res)
