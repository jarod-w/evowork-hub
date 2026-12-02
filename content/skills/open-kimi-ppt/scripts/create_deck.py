#!/usr/bin/env python3
"""Create a supported text/steps PPTD project and editable PPTX, entirely locally."""
import argparse
from html import escape
import json
from pathlib import Path
import sys
from runtime import require_office
require_office(("pptx", "PIL"))
import yaml
from export_pptx import export_pptx

def create_deck(content, output):
    if not isinstance(content, dict) or not isinstance(content.get("title"), str) or not content["title"].strip():
        raise ValueError("title is required")
    if set(content) - {"title", "slides"}:
        raise ValueError("unsupported root fields; use the advanced workflow for other elements")
    def width(value):
        return sum(1 if ord(char) > 255 else 0.6 for char in value)
    slides = content.get("slides")
    if not isinstance(slides, list) or not 1 <= len(slides) <= 40:
        raise ValueError("slides must contain 1 to 40 slides")
    for slide in slides:
        if not isinstance(slide, dict) or not isinstance(slide.get("title"), str) or not 1 <= len(slide["title"]) <= 70:
            raise ValueError("each slide needs a title of at most 70 characters")
        if set(slide) - {"title", "bullets"}:
            raise ValueError("unsupported slide fields; use the advanced workflow for other elements")
        if width(slide["title"]) > 42:
            raise ValueError("title exceeds two safe lines; shorten or split it")
        bullets = slide.get("bullets", [])
        if not isinstance(bullets, list) or len(bullets) > 6 or any(not isinstance(v, str) or not 1 <= len(v) <= 90 or width(v) > 32 for v in bullets):
            raise ValueError("each slide supports up to 6 single-line bullets (up to 32 full-width or 53 Latin characters); split longer material into slides")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "pages").mkdir()
    (output / "media").mkdir()
    manifest = {"version": "v2", "title": content["title"], "size": [960,540], "pages": []}
    for number, slide in enumerate(slides, 1):
        elements = [{"elementId":"title", "elementType":"text", "bounds":[64,40,832,96], "content":{"fontSize":34,"fontFamily":{"latin":"Arial","ea":"Noto Sans SC"},"color":"#102B46","text":"<p>"+escape(slide["title"])+"</p>"}}]
        for index, value in enumerate(slide.get("bullets", [])):
            elements.append({"elementId":"body-"+str(index+1),"elementType":"text","bounds":[64,145+index*52,832,48],"content":{"fontSize":23,"fontFamily":{"latin":"Arial","ea":"Noto Sans SC"},"color":"#253B53","text":"<p>"+escape(value)+"</p>"}})
        page_name = "pages/"+str(number)+".page"
        manifest["pages"].append(page_name)
        (output/page_name).write_text(yaml.safe_dump({"background":{"type":"solid","color":"#FFFFFF"},"elements":elements},allow_unicode=True),encoding="utf-8")
    manifest_path=output/"deck.pptd"
    manifest_path.write_text(yaml.safe_dump(manifest,allow_unicode=True),encoding="utf-8")
    result=export_pptx(manifest_path,output/"deck.pptx","fade",False)
    result.update({"ok":True,"project":str(output),"manifest":str(manifest_path),"pageCount":len(slides)})
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    print(json.dumps(create_deck(json.loads(args.input.read_text(encoding="utf-8-sig")),args.output),ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except (OSError,ValueError,RuntimeError) as error:
        print(json.dumps({"ok":False,"error":str(error)},ensure_ascii=False),file=sys.stderr)
        sys.exit(2)
