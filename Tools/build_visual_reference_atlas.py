"""Assemble the complete Visual Reference Atlas (00_Admin/VISUAL_REFERENCE_ATLAS.md) and
machine-readable Multi-View Scene Graph (00_Admin/visual_reference_graph.json) from
Zone A (curated directly) and the full unabridged transcripts of the 7 research subagents
covering all 326 unique exterior reference photos in References/.
"""
from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parents[1]
BRAIN = Path(r"C:\Users\U_M16X2\.gemini\antigravity\brain")
ATLAS_MD = ROOT / "00_Admin" / "VISUAL_REFERENCE_ATLAS.md"
GRAPH_JSON = ROOT / "00_Admin" / "visual_reference_graph.json"
INV_JSON = ROOT / "00_Admin" / "visual_reference_inventory_tmp.json"

SUBAGENTS = [
    ("Zone B — Палисадник, планы, кадастр, дворовой фасад (26 фото)", "dc1d8c82-2903-4651-91f6-7e553a4b0008"),
    ("Zone C1 — Google Panoramas & Yandex Panoramas (42 фото)", "06387d66-a3b3-4942-80fa-31b25d0d4791"),
    ("Zone C2 — Круговые панорамы P001..P008 (58 фото)", "0757a510-9454-4bad-b098-3a3ccc9b445d"),
    ("Zone D1 — Двор, балерины, гаражи, 4с2, площадки (48 фото)", "ee60d6d4-9a4d-470f-8b4b-bd40abc896f0"),
    ("Zone D2a — PhotoExpansion/root часть 1 (35 фото)", "88faddb1-0337-46e3-8a5f-e48194718129"),
    ("Zone D2b — PhotoExpansion/root часть 2 (29 фото)", "0e30e867-08bc-40c6-b527-b400242c2bf3"),
    ("Zone E — Фасад, подъезды, торцы, соцсети (91 фото)", "6df57633-a90b-46d6-a8a0-10be707540cf"),
]


def extract_subagent_reports(conv_id: str) -> str:
    """Extract all send_message payloads to parent (or final assistant text) from transcript_full.jsonl."""
    p = BRAIN / conv_id / ".system_generated" / "logs" / "transcript_full.jsonl"
    if not p.is_file():
        p = BRAIN / conv_id / ".system_generated" / "logs" / "transcript.jsonl"
    if not p.is_file():
        return f"> [MISSING TRANSCRIPT for {conv_id}]"

    sent_chunks = []
    last_assistant = ""
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        # Look for send_message tool calls to parent or assistant text outputs
        s = json.dumps(rec, ensure_ascii=False)
        if '"send_message"' in s:
            # Find Message argument recursively
            def find_msgs(obj):
                if isinstance(obj, dict):
                    if obj.get("name") == "send_message" or obj.get("toolName") == "send_message":
                        args = obj.get("args") or obj.get("arguments") or obj.get("input") or {}
                        if isinstance(args, str):
                            try:
                                args = json.loads(args)
                            except Exception:
                                args = {}
                        msg = args.get("Message") or args.get("message")
                        if msg and len(msg) > 200:
                            sent_chunks.append(msg)
                    for v in obj.values():
                        find_msgs(v)
                elif isinstance(obj, list):
                    for it in obj:
                        find_msgs(it)
            find_msgs(rec)
        # Also track long assistant markdown responses
        if rec.get("role") in ("assistant", "model") or rec.get("type") == "assistant":
            txt = rec.get("content") or rec.get("text") or ""
            if isinstance(txt, list):
                txt = "\n".join(x.get("text", "") for x in txt if isinstance(x, dict))
            if isinstance(txt, str) and len(txt) > 500:
                last_assistant = txt

    # Prefer the latest detailed multi-part send_message pass if subagent re-sent after user detail request
    if sent_chunks:
        # Check if later chunks are numbered parts ("Часть 1", "Часть 2", ...)
        detailed = [c for c in sent_chunks if any(k in c for k in ("Часть ", "сверхдетальн", "Детализированный", "Подробнейший", "машин", "люк"))]
        if detailed:
            # Deduplicate identical chunks while preserving order
            uniq = []
            seen = set()
            for c in detailed:
                key = c[:200]
                if key not in seen:
                    seen.add(key)
                    uniq.append(c)
            return "\n\n---\n\n".join(uniq)
        return sent_chunks[-1]
    return last_assistant or f"> [NO REPORT EXTRACTED for {conv_id}]"


def build_graph(full_md: str, inventory: dict) -> dict:
    """Build machine-readable Multi-View Scene Graph (MSG) from the assembled Atlas."""
    anchors = {
        "A01": {"name": "Дом №4 (дворовой фасад, подъезды 1–6)", "permanence": "STATIC"},
        "A02": {"name": "Дом №4 (речной фасад, набережная, витрины 1-го этажа)", "permanence": "STATIC"},
        "A03": {"name": "Южный въезд во двор (ворота, калитка, будка охраны, зелёный короб)", "permanence": "STATIC"},
        "A04": {"name": "Собачья площадка (REF-008: розовая ограда, сетка, калитка, беседка)", "permanence": "STATIC"},
        "A05": {"name": "Палисадник с каменным арочным мостиком и хостами", "permanence": "STATIC"},
        "A06": {"name": "Гараж с синей табличкой и бирюзовой росписью с утками + 2 аиста (у собачьей площадки)", "permanence": "STATIC"},
        "A07": {"name": "Торец гаражного ряда у 4с2: жёлтая ромбовидная панель + бирюзовая роспись с мостиком", "permanence": "STATIC"},
        "A08": {"name": "Физически соединённые гаражные ряды (G-N, G-SW, левый ряд)", "permanence": "STATIC"},
        "A09": {"name": "Котельная 4с2 (терракотовые стены, тёмная кровля)", "permanence": "STATIC"},
        "A10": {"name": "Скульптура «Балерины» на розовом гранитном постаменте с бронзовой плитой", "permanence": "STATIC"},
        "A11": {"name": "Детская площадка (REF-025: бордовое покрытие, качели, песочница, городок)", "permanence": "STATIC"},
        "A12": {"name": "Спортплощадка / баскетбол / воркаут (REF-022, PH-008)", "permanence": "STATIC"},
        "A13": {"name": "Дом №6 («Российский клуб экономистов» / «Экономика»)", "permanence": "STATIC"},
        "A14": {"name": "Мост Богдана Хмельницкого и Москва-река", "permanence": "STATIC"},
        "A15": {"name": "Киевский вокзал, ТЦ Европейский, Москва-Сити, гостиница «Украина»", "permanence": "STATIC"},
        "A16": {"name": "ТЭЦ (2 красно-белые трубы) и Саввинская/Бережковская набережные", "permanence": "STATIC"},
        "A17": {"name": "Соседний комплекс 2А (краснокирпичное с арками + белый 8-эт. спортцентр) и северный торец д. 4", "permanence": "STATIC"},
        "A18": {"name": "Дом №8 («Салон красоты» / «Ремит») и строение 10с4 (белый с синими пилястрами)", "permanence": "STATIC"},
    }
    permanence_taxonomy = {
        "STATIC": ["здания", "фасады", "подъезды", "спуски в подвал", "бордюры", "покрытия", "постоянные ограды", "ворота и короб", "будка охраны", "беседка", "балерины", "мостик", "расписные стены", "фонарные столбы", "люки", "скамейки", "урны", "крупные деревья"],
        "SEMI_STATIC_EPOCH": ["вывески 1-го этажа (МИКРОДИН 2019 -> FLEXFORM/BAXTER/Трио 2024-2026)", "цвет будки 4с4 (коричневый 2016 -> синий 2021 -> сине-зелёный 2025)", "цвет северного забора (чёрный 2021 -> синий 2025)", "бетонные полусферы", "сезонные цветники/снег/листва"],
        "TRANSIENT": ["автомобили", "такси", "каршеринг", "пешеходы", "собаки", "велосипеды", "самокаты", "строительные леса", "мешки", "дорожные конусы и вехи"],
    }
    all_files = [rel for lst in inventory.values() for rel in lst]
    mentioned = sum(1 for rel in all_files if rel.split("/")[-1] in full_md)
    edges = []
    for m in re.finditer(r"↔[^\n]+", full_md):
        edges.append(m.group(0).strip())
    return {
        "schema_version": 1,
        "methodology": "Visual Reference Bible + Multi-View Scene Graph (MSG) + Cross-View Spatial Anchoring + Permanence Layering",
        "total_unique_exterior_candidates": len(all_files),
        "described_in_atlas": mentioned,
        "permanence_taxonomy": permanence_taxonomy,
        "anchors": anchors,
        "cross_view_links_count": len(edges),
        "sample_cross_view_links": edges[:40],
    }


def main():
    base_md = ATLAS_MD.read_text(encoding="utf-8")
    # Strip any previously appended subagent zones to stay idempotent
    marker = "\n<!-- SUBAGENT_ZONES_BEGIN -->\n"
    if marker in base_md:
        base_md = base_md.split(marker)[0]

    permanence_note = """
---

## 0.1. Классификация объектов по постоянству (Permanence Layering)

При чтении карточек ниже **строго различать три слоя**:
- **`STATIC` (капитальные / постоянные):** здания, фасады, подъезды, подвальные спуски, бордюры, дорожки, постоянные заборы, откатные ворота и зелёный короб, будка охраны, беседка, балерины, мостик, расписные стены гаражей, фонари, люки, скамейки, урны, деревья. **Основа 3D-реконструкции.**
- **`SEMI-STATIC / EPOCH` (меняющиеся по годам 2016–2026):** коммерческие вывески (`МИКРОДИН` 2019 → `FLEXFORM` / `BAXTER` / `Трио-интерьер` 2025), цвет будки `4с4` (коричневый 2016 → синий 2021 → сине-зелёный 2025), цвет северного забора (чёрный 2021 → синий 2025), полусферы, сезонные цветники и листва. **Фиксируются с указанием года.**
- **`TRANSIENT` (временные / динамические):** припаркованные и едущие автомобили, такси, каршеринг, пешеходы, собаки, велосипеды, самокаты, строительные леса, мешки, оранжевые конусы и вехи. **Описываются для масштаба, парковочных зон и перекрёстной связки кадров одного дня, но не моделируются как капитальная архитектура.**
"""
    if "## 0.1. Классификация объектов по постоянству" not in base_md:
        base_md = base_md.replace("\n## Зона A —", permanence_note + "\n## Зона A —", 1)

    parts = [base_md, marker]
    stats = {}
    for title, cid in SUBAGENTS:
        body = extract_subagent_reports(cid)
        stats[title] = len(body)
        parts.append(f"\n---\n\n# {title}\n\n{body}\n")

    full_md = "\n".join(parts)
    ATLAS_MD.write_text(full_md, encoding="utf-8")

    inventory = json.loads(INV_JSON.read_text(encoding="utf-8")) if INV_JSON.is_file() else {}
    graph = build_graph(full_md, inventory)
    GRAPH_JSON.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ATLAS_BUILT", json.dumps({
        "atlas_bytes": len(full_md.encode("utf-8")),
        "described": graph["described_in_atlas"],
        "total_candidates": graph["total_unique_exterior_candidates"],
        "cross_view_links": graph["cross_view_links_count"],
        "zone_chars": stats,
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
