"""Kişi 3 - Görev 6: Kişi 1, 2 ve 3 slaytlarını tek sunumda birleştirir.

Kullanım:
    python scripts/sunum_birlestir.py [sunum/Kisi2_Slaytlar.pptx]
Kişi 2 dosyası verilmezse yerine işaretli bir yer tutucu slayt konur.
Çıktı: sunum/YMH437_Sunum_Birlesik.pptx  (sıra: 20 dk planına göre)
  Kişi 1 slayt 1-3 → Kişi 2 → Kişi 3 → Kişi 1 slayt 4-7 → Soru-cevap
Ekip adlarını aşağıdaki EKIP listesinde doldurun.
"""
import copy
import io
import sys
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Pt

EKIP = ["[Kişi 1 adı]", "[Kişi 2 adı]", "[Kişi 3 adı]"]
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def copy_slide(src, dst):
    layouts = {l.name: l for l in dst.slide_layouts}
    layout = layouts.get(src.slide_layout.name) or layouts.get("CONTENT") or dst.slide_layouts[-1]
    new = dst.slides.add_slide(layout)
    for sh in list(new.shapes):
        sh._element.getparent().remove(sh._element)
    for el in src.shapes._spTree:
        if el.tag.endswith(("}nvGrpSpPr", "}grpSpPr")):
            continue
        el = copy.deepcopy(el)
        for node in el.iter():
            for attr in (R + "embed", R + "id", R + "link"):
                rid = node.get(attr)
                if rid and rid in src.part.rels:
                    rel = src.part.rels[rid]
                    if rel.is_external:
                        node.set(attr, new.part.relate_to(rel.target_ref, rel.reltype, is_external=True))
                    elif rel.reltype == RT.IMAGE:
                        # Dosyalarda aynı adlı görseller var (image1.png); yeniden adlandırılmazsa
                        # PowerPoint birleşik dosyayı açamaz.
                        _, yeni = new.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))
                        node.set(attr, yeni)
                    else:
                        node.set(attr, new.part.relate_to(rel.target_part, rel.reltype))
        new.shapes._spTree.append(el)
    if src.has_notes_slide:
        new.notes_slide.notes_text_frame.text = src.notes_slide.notes_text_frame.text
    return new


def placeholder(dst, title, sub):
    s = dst.slides.add_slide({l.name: l for l in dst.slide_layouts}["DARK"])
    s.placeholders[100].text = title
    s.placeholders[101].text = sub
    return s


def main(k2_path):
    base = Presentation("sunum/Kisi1_Slaytlar.pptx")
    k1 = list(base.slides)
    k3 = list(Presentation("sunum/Kisi3_Slaytlar.pptx").slides)
    out = Presentation("sunum/Kisi1_Slaytlar.pptx")
    ids = out.slides._sldIdLst
    for sid in list(ids):
        out.part.drop_rel(sid.rId); ids.remove(sid)
    # kapak
    placeholder(out, "Aynı uygulama, iki bulut modeli",
                "YMH437 Bulut Bilişim · " + " · ".join(EKIP))
    for s in k1[1:3]:
        copy_slide(s, out)
    if k2_path:
        for s in Presentation(k2_path).slides:
            copy_slide(s, out)
    else:
        placeholder(out, "KİŞİ 2: IaaS bölümü buraya gelecek", "Kisi2_Slaytlar.pptx ile betiği yeniden çalıştırın")
    for s in k3:
        copy_slide(s, out)
    for s in k1[3:]:
        copy_slide(s, out)
    placeholder(out, "Soru-cevap", "Herkes kendi teknik alanındaki soruları yanıtlar · " + " · ".join(EKIP))
    # alt bilgiyi tüm şablonda nötrle
    for lay in out.slide_layouts:
        for sh in lay.shapes:
            if sh.has_text_frame and "· Kişi 1" in sh.text_frame.text:
                for r in sh.text_frame.paragraphs[0].runs:
                    r.text = r.text.replace(" · Kişi 1", "")
    out.save("sunum/YMH437_Sunum_Birlesik.pptx")
    print("sunum/YMH437_Sunum_Birlesik.pptx", len(out.slides._sldIdLst), "slayt")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
