"""Generate private OpenOCD scripts; never connect to hardware."""
import argparse, hashlib, struct, subprocess, sys
from pathlib import Path

def generate(source, dns, output):
    source, output = Path(source), Path(output)
    original = source.read_bytes()
    if len(original) == 2097152:
        original = original[0x90000:0x91000]
    if len(original) != 4096 or hashlib.sha256(original).hexdigest() != 'df8d33ef5afc365ea3e1fb7f748afb27dd12da449e732fac33c1a021a54586b6':
        raise ValueError('Unsupported original sector')
    output.mkdir(mode=0o700)
    (output/'original.bin').write_bytes(original)
    subprocess.run([sys.executable, str(Path(__file__).with_name('patch_dns.py')), str(output/'original.bin'), str(output/'patched.bin'), '--dns', dns], check=True)
    def words(data):
        return '\n'.join('        '+' '.join(f'0x{v:08X}' for v in row) for row in [struct.unpack('<8I',data[i:i+32]) for i in range(0,4096,32)])
    for template in Path(__file__).with_name('templates').glob('*.tcl.in'):
        text = template.read_text().replace('@ORIGINAL@', words(original)).replace('@PATCHED@', words((output/'patched.bin').read_bytes()))
        (output/template.stem).write_text(text)
    print('Private scripts generated; review before use.')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input'); p.add_argument('output'); p.add_argument('--dns',required=True)
    a=p.parse_args(); generate(a.input,a.dns,a.output)
