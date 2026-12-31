"""Store the field ledger compressed, without machine-specific timestamps."""
import gzip
from pathlib import Path


def pack():
    folder = Path(__file__).parent
    path = folder/'replay.csv'
    with (folder/'replay.csv.gz').open('wb') as output:
        with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as archive:
            archive.write(path.read_bytes())
    path.unlink()


if __name__=='__main__':
    pack()
