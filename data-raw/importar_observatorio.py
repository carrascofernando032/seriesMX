"""Desde la raíz del paquete, ejecutar python data-raw/importar_observatorio.py RUTA/dist/datos"""
import gzip, json, lzma, sys
from pathlib import Path

dest = Path('inst/catalogos')
dest.mkdir(parents=True, exist_ok=True)
for name, expected in [('inegi', 89535), ('banxico', 131512)]:
    with gzip.open(Path(sys.argv[1]) / (name + '.json.gz')) as src:
        rows = json.load(src)['series']
    if len(rows) != expected or len({r[0] for r in rows}) != expected:
        raise ValueError('Revisar el corte y las claves de ' + name)
    fields = ['clave', 'periodicidad', 'unidad', 'multiplicador', 'fuente_estadistica',
              'nota_fuente', 'estatus_observacion', 'cifra', 'estado_metadatos',
              'http_metadatos', 'fecha_utc']
    table = ['\t'.join(fields)]
    for row in rows:
        m = row[6]
        values = [row[0], m.get('periodicidad') or m.get('etiqueta_CL_FREQ'),
                  m.get('unidad') or m.get('etiqueta_CL_UNIT'), m.get('etiqueta_CL_UNID_MULT'),
                  m.get('etiqueta_CL_SOURCE'), m.get('etiqueta_CL_NOTE'), m.get('etiqueta_CL_STATUS'),
                  m.get('cifra'), m.get('estado'), m.get('http'), m.get('fecha_utc')]
        table.append('\t'.join('' if v is None else str(v).replace('\t',' ').replace('\n',' ').replace('\r',' ') for v in values))
    with lzma.open(dest / (name + '.tsv.xz'), 'wt', encoding='utf-8', newline='\n') as out:
        out.write('\n'.join(table) + '\n')
