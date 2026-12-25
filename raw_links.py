"""Extract candidate links without publishing camera numbers or names."""
from raw_sensitivity import read, save, hashed, cache
import tifffile, exifread, xml.etree.ElementTree as ET

def token(value):
    text=str(value or '').strip().lower().strip('\0 ')
    return hashed(text.encode())[:16] if text else 'unknown'

def links(path):
    with tifffile.TiffFile(path) as f:
        tags=f.pages[0].tags
        serial=tags.valueof(50735)
        artist=tags.valueof(315)
        xmp=tags.valueof(700)
        creators=[]
        if xmp:
            for entry in ET.fromstring(xmp).iter('{http://purl.org/dc/elements/1.1/}creator'):
                creators.extend(x.strip() for x in entry.itertext() if x.strip())
    with path.open('rb') as f:
        maker=exifread.process_file(f).get('MakerNote SerialNumber')
    return dict(file=path.name,dng50735=token(serial),maker_serial=token(maker),
                artist315=token(artist),dc_creator=token('|'.join(creators)))
if __name__=='__main__':
    rows=[links(cache/r['file']) for r in read('raw_downloads.csv') if not r.get('failure')]
    save('raw_links.csv',rows)
    for r in rows:print(*r.values())
