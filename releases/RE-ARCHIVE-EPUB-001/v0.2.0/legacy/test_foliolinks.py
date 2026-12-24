from pathlib import Path
import random
import tempfile
import unittest
from zipfile import ZIP_STORED,ZipFile,ZipInfo
from foliolinks import audit

def make(path,order,broken=False):
    chapters=['first','space chapter','last']
    with ZipFile(path,'w') as z:
        z.writestr(ZipInfo('mimetype'),b'application/epub+zip',compress_type=ZIP_STORED)
        z.writestr('META-INF/container.xml','<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0"><rootfiles><rootfile full-path="OPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        items=''.join(f'<item id="c{i}" href="../Text/{name.replace(" ","%20")}.xhtml" media-type="application/xhtml+xml"/>' for i,name in enumerate(chapters))
        items+='<item id="nav" href="../Text/nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
        spine=''.join(f'<itemref idref="c{i}"/>' for i in order)
        if broken:
            spine+='<itemref idref="missing"/>'
        z.writestr('OPS/content.opf','<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:example:foliolinks</dc:identifier><dc:title>FolioLinks Example</dc:title><dc:language>en</dc:language><meta property="dcterms:modified">2026-12-15T00:00:00Z</meta></metadata><manifest>'+items+'</manifest><spine>'+spine+'</spine></package>')
        for name in chapters:
            z.writestr('Text/'+name+'.xhtml',f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{name}</title></head><body><p>{name}</p></body></html>')
        z.writestr('Text/nav.xhtml','<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Navigation</title></head><body><nav epub:type="toc"><ol><li><a href="first.xhtml">First</a></li></ol></nav></body></html>')

class FolioTests(unittest.TestCase):
    def test_fixture(self):
        r=audit(Path(__file__).with_name('EXAMPLE.epub'))
        self.assertEqual(r,{'package':'OPS/content.opf','manifest_resources':4,'reading_order':['Text/first.xhtml','Text/space chapter.xhtml','Text/last.xhtml']})
    def test_order_independent(self):
        from itertools import permutations
        with tempfile.TemporaryDirectory() as t:
            for order in permutations(range(3)):
                p=Path(t)/'volume.epub'
                make(p,order)
                names=['first','space chapter','last']
                self.assertEqual(audit(p)['reading_order'],['Text/'+names[i]+'.xhtml' for i in order])
    def test_invalid(self):
        with self.assertRaisesRegex(ValueError,'unknown manifest ID'):
            audit(Path(__file__).with_name('INVALID.epub'))
