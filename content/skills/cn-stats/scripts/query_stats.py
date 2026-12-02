#!/usr/bin/env python3
"""Read public annual indicators using validated metadata and an array-valued dts."""
import argparse
import json
from pathlib import Path
import ssl
import sys
import urllib.parse
import urllib.request

BASE = "https://data.stats.gov.cn/dg/website/publicrelease/web/external"

def fetch_json(path, params=None, data=None):
    url = BASE + path
    if params is not None:
        url += "?" + urllib.parse.urlencode(params)
    headers = {"Referer":"https://data.stats.gov.cn/dg/website/page.html", "Accept":"application/json"}
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json;charset=UTF-8"
        body = json.dumps(data,ensure_ascii=False).encode("utf-8")
    context = ssl.create_default_context()
    if sys.platform == "darwin" and Path("/etc/ssl/cert.pem").is_file():
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    with urllib.request.urlopen(urllib.request.Request(url,data=body,headers=headers),timeout=20,context=context) as response:
        result = json.loads(response.read().decode("utf-8"))
    if result.get("success") is False or result.get("error"):
        raise ValueError("STATISTICS_API_ERROR: " + str(result.get("message") or result.get("error")))
    return result

def query_annual(indicator,year,request=fetch_json,indicator_id=None):
    if not isinstance(year,int) or isinstance(year,bool) or not 1000 <= year <= 9999:
        raise ValueError("year must be a four-digit integer")
    roots = request("/new/queryIndexTreeAsync",params={"pid":"","code":3}).get("data",[])
    if not roots or not roots[0].get("_id"):
        raise ValueError("Missing annual root metadata")
    root_id = roots[0]["_id"]
    candidates = request("/new/queryIndicatorsByCid",params={"cid":"","dt":"","rootId":root_id,"name":indicator}).get("data",{}).get("list",[])
    exact = [item for item in candidates if str(item.get("_name","")).strip() == indicator.strip() or str(item.get("i_showname","")).strip() == indicator.strip()]
    if indicator_id is not None:
        exact = [item for item in exact if item.get("_id") == indicator_id]
    if len(exact) != 1:
        raise ValueError("AMBIGUOUS_INDICATOR: " + json.dumps([{k:i.get(k) for k in ("_id","_name","i_showname","catalogid","i_annotation")} for i in candidates],ensure_ascii=False))
    item = exact[0]
    if not item.get("catalogid"):
        raise ValueError("Missing category metadata for the selected indicator")
    payload = {"cid":item["catalogid"],"indicatorIds":[item["_id"]],"daCatalogId":"","das":[{"text":"全国","value":"000000000000"}],"showType":"1","dts":[str(year)+"YY"],"rootId":root_id}
    response = request("/stream/esData",data=payload)
    rows=[]
    for period in response.get("data",[]):
        for value in period.get("values",[]):
            if value.get("_id") == item["_id"]:
                rows.append({"period":period.get("name"),"indicator":value.get("_name"),"area":value.get("da_name"),"value":value.get("value"),"unit":value.get("du_name")})
    if not rows:
        raise ValueError("NO_DATA: request succeeded but the selected year/indicator has no values")
    return {"ok":True,"source":BASE+"/stream/esData","year":year,"indicatorId":item["_id"],"dts":payload["dts"],"rows":rows}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--indicator",required=True)
    parser.add_argument("--year",required=True,type=int)
    parser.add_argument("--indicator-id",help="Select an exact ID from current search metadata when names are ambiguous")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result=query_annual(args.indicator,args.year,indicator_id=args.indicator_id)
    text=json.dumps(result,ensure_ascii=False,indent=2)
    if args.output:
        with args.output.open("x",encoding="utf-8") as stream:stream.write(text+"\n")
    print(text)

if __name__ == "__main__":
    try:main()
    except Exception as error:
        print(json.dumps({"ok":False,"error":str(error)},ensure_ascii=False),file=sys.stderr)
        sys.exit(2)
