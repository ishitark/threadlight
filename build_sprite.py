"""Bundle scanner and sample label for the single-file private HTTP service."""
import base64
from pathlib import Path
def bundle():
    page = Path("index.html").read_text()
    script = Path("docs/vendor/jsQR.js").read_text()
    license_text = Path("docs/vendor/jsQR-LICENSE.txt").read_text()
    label = base64.b64encode(Path("docs/invoice-label.png").read_bytes()).decode()
    return page.replace('<script src="vendor/jsQR.js"></script>',
                        '<script>/* jsQR 1.4.0\n' + license_text + '*/\n' + script + '</script>'
                        ).replace('href="invoice-label.png"', 'href="data:image/png;base64,' + label + '"')
if __name__ == "__main__":
    print(bundle())
