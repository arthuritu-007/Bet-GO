"""Genera un visor web estático de la base de datos BetGO.

Uso:  python tools/export_db_viewer.py
Salida: db-viewer/index.html  (servir con: python -m http.server 8080 --directory db-viewer)
"""
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, 'db', 'betgo.sqlite')
OUT_DIR = os.path.join(ROOT, 'db-viewer')
OUT_HTML = os.path.join(OUT_DIR, 'index.html')

HTML_TEMPLATE = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>BetGO · Visor de base de datos</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
<style>
:root{
  --bg:#0b1220;--bg-deep:#070d18;--panel:#121b2b;--panel-2:#182338;--panel-3:#1e2c45;
  --line:#27374f;--line-soft:#1c2a3f;--text:#e8eef7;--muted:#8fa0b8;--muted-2:#6b7c93;
  --accent:#5b9cff;--accent-strong:#4285f4;--mint:#38bdf8;--orange:#ffc28b;--danger:#ff8478;
}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:var(--bg);color:var(--text);font-family:'DM Sans','Segoe UI',sans-serif;font-size:14px}
h1,h2,h3{font-family:'Manrope','Segoe UI',sans-serif;margin:0;color:#fff}
button{font:inherit;cursor:pointer;border:none;background:none;color:inherit}
code,.mono{font-family:'JetBrains Mono',Consolas,monospace}
.shell{display:flex;min-height:100vh}
.sidebar{width:290px;flex-shrink:0;background:var(--bg-deep);border-right:1px solid var(--line-soft);padding:22px 14px;overflow-y:auto}
.brand{display:flex;align-items:center;gap:11px;padding:2px 8px 20px}
.mark{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(135deg,#7db2ff,#2f6feb);color:#071224;font-weight:800;font-family:Manrope;font-size:12px}
.brand strong{font-family:Manrope;font-size:18px}
.brand small{display:block;color:var(--muted-2);font-size:10px;letter-spacing:.14em;text-transform:uppercase;margin-top:2px}
.side-label{font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted-2);padding:14px 10px 8px;font-weight:700}
.tbl-item{width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;border-radius:10px;color:var(--muted);text-align:left;font-size:12.5px;border:1px solid transparent;transition:.15s}
.tbl-item:hover{background:var(--panel);color:var(--text)}
.tbl-item.active{background:var(--panel-2);border-color:var(--mint-dim,#23436b);color:#fff}
.tbl-item .cnt{font-size:10.5px;background:var(--panel-3);color:var(--mint);border-radius:999px;padding:2px 8px;font-weight:700}
.main{flex:1;min-width:0;padding:28px 32px 60px;overflow-x:auto}
.page-head p{color:var(--muted);margin:8px 0 0}
.page-head h1{font-size:28px}
.eyebrow{font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--mint);font-weight:700;margin:0 0 8px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:22px 0}
.card{background:var(--panel);border:1px solid var(--line-soft);border-radius:13px;padding:16px}
.card .v{font-family:Manrope;font-size:24px;font-weight:800;color:#fff}
.card .l{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted-2);margin-top:4px}
.section{background:var(--panel);border:1px solid var(--line-soft);border-radius:15px;padding:22px;margin-bottom:22px}
.section h2{font-size:18px;margin-bottom:4px}
.section .sub{color:var(--muted);font-size:12.5px;margin-bottom:16px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{text-align:left;color:var(--muted-2);font-size:10px;letter-spacing:.12em;text-transform:uppercase;padding:10px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:10px;border-bottom:1px solid var(--line-soft);vertical-align:top;max-width:340px}
tr:hover td{background:rgba(91,156,255,.05)}
td.mono{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--mint)}
.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:10px;font-weight:700;letter-spacing:.06em}
.pill.pk{background:rgba(255,194,138,.12);color:var(--orange)}
.pill.fk{background:rgba(56,189,248,.12);color:var(--mint)}
.pill.uq{background:rgba(165,180,252,.12);color:var(--purple,#a5b4fc)}
.pill.nn{background:rgba(91,156,255,.12);color:var(--accent)}
.tbl-scroll{overflow-x:auto}
.note{font-size:11.5px;color:var(--muted-2);margin-top:14px}
@media (max-width:900px){.shell{flex-direction:column}.sidebar{width:100%}}
</style>
</head>
<body>
<div class="shell">
  <aside class="sidebar">
    <div class="brand">
      <div class="mark">BG</div>
      <div><strong>BetGO</strong><small>Visor de BD</small></div>
    </div>
    <div class="side-label">Tablas</div>
    <nav id="nav"></nav>
    <div class="side-label">Modelo</div>
    <button class="tbl-item" data-view="overview"><span>Resumen del esquema</span></button>
  </aside>
  <main class="main" id="main"></main>
</div>
<script>
const DATA = __DATA__;

function fmt(v) {
  if (v === null || v === undefined) return '<span style="color:var(--muted-2)">NULL</span>';
  const s = String(v);
  return s.length > 120 ? s.slice(0, 120) + '…' : s;
}

function renderNav(active) {
  const nav = document.getElementById('nav');
  nav.innerHTML = DATA.tables.map(t =>
    `<button class="tbl-item ${active === t.name ? 'active' : ''}" data-view="${t.name}">
       <span class="mono">${t.name}</span><span class="cnt">${t.rows.length}</span>
     </button>`).join('');
  nav.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
    history.replaceState(null, '', '#' + b.dataset.view);
    route();
  }));
  document.querySelector('[data-view="overview"]').classList.toggle('active', active === 'overview');
  document.querySelector('[data-view="overview"]').onclick = () => { history.replaceState(null, '', '#overview'); route(); };
}

function colBadge(c) {
  let out = '';
  if (c.pk) out += '<span class="pill pk">PK</span> ';
  if (c.fk) out += '<span class="pill fk">FK → ' + c.fk + '</span> ';
  if (c.unique && !c.pk) out += '<span class="pill uq">UQ</span> ';
  if (c.notnull && !c.pk) out += '<span class="pill nn">NN</span> ';
  return out.trim();
}

function renderOverview() {
  const totalRows = DATA.tables.reduce((a, t) => a + t.rows.length, 0);
  return `
    <header class="page-head">
      <p class="eyebrow">Modelo de datos</p>
      <h1>Resumen del esquema</h1>
      <p>SQLite <span class="mono">${DATA.file}</span> · esquema documentado en <span class="mono">05_Base_de_Datos.pdf</span>. Selecciona una tabla en el panel izquierdo para ver columnas y registros.</p>
    </header>
    <div class="cards">
      <div class="card"><div class="v">${DATA.tables.length}</div><div class="l">Tablas</div></div>
      <div class="card"><div class="v">${totalRows}</div><div class="l">Registros totales</div></div>
      <div class="card"><div class="v">${DATA.relations.length}</div><div class="l">Relaciones FK</div></div>
      <div class="card"><div class="v">18+</div><div class="l">Audiencia · sin dinero real</div></div>
    </div>
    <section class="section">
      <h2>Tablas y registros</h2>
      <div class="sub">Áreas: usuarios, aprendizaje, simulación deportiva y gamificación.</div>
      <div class="tbl-scroll"><table>
        <thead><tr><th>Tabla</th><th>Registros</th><th>Columnas</th><th>Propósito</th></tr></thead>
        <tbody>${DATA.tables.map(t => `
          <tr>
            <td class="mono">${t.name}</td>
            <td>${t.rows.length}</td>
            <td>${t.columns.length}</td>
            <td>${t.purpose || ''}</td>
          </tr>`).join('')}
        </tbody>
      </table></div>
    </section>
    <section class="section">
      <h2>Relaciones principales</h2>
      <div class="sub">Claves foráneas declaradas en el esquema.</div>
      <div class="tbl-scroll"><table>
        <thead><tr><th>Tabla origen</th><th>Columna</th><th>Tabla destino</th></tr></thead>
        <tbody>${DATA.relations.map(r => `
          <tr><td class="mono">${r.from_table}</td><td class="mono">${r.from_col}</td><td class="mono">${r.to_table}.${r.to_col}</td></tr>`).join('')}
        </tbody>
      </table></div>
    </section>
    <p class="note">Generado con tools/export_db_viewer.py · datos demo para presentación del proyecto BetGO.</p>
  `;
}

function renderTable(name) {
  const t = DATA.tables.find(x => x.name === name);
  if (!t) return renderOverview();
  return `
    <header class="page-head">
      <p class="eyebrow">Tabla</p>
      <h1 class="mono">${t.name}</h1>
      <p>${t.purpose || ''} · ${t.rows.length} registros · ${t.columns.length} columnas</p>
    </header>
    <section class="section">
      <h2>Estructura</h2>
      <div class="sub">Tipos SQLite, claves y restricciones.</div>
      <div class="tbl-scroll"><table>
        <thead><tr><th>#</th><th>Columna</th><th>Tipo</th><th>Restricciones</th></tr></thead>
        <tbody>${t.columns.map((c, i) => `
          <tr>
            <td>${i + 1}</td>
            <td class="mono">${c.name}</td>
            <td class="mono">${c.type || '—'}</td>
            <td>${colBadge(c)}</td>
          </tr>`).join('')}
        </tbody>
      </table></div>
    </section>
    <section class="section">
      <h2>Datos</h2>
      <div class="sub">Registros almacenados (vista de demostración).</div>
      <div class="tbl-scroll"><table>
        <thead><tr>${t.columns.map(c => `<th>${c.name}</th>`).join('')}</tr></thead>
        <tbody>${t.rows.map(r => `
          <tr>${t.columns.map(c => {
            const v = r[c.name];
            const isNum = typeof v === 'number';
            return `<td class="${isNum || c.name === 'email' ? 'mono' : ''}">${fmt(v)}</td>`;
          }).join('')}</tr>`).join('')}
        </tbody>
      </table></div>
      ${t.rows.length ? '' : '<p class="note">Sin registros.</p>'}
    </section>
    <p class="note">Generado con tools/export_db_viewer.py · datos demo para presentación del proyecto BetGO.</p>
  `;
}

function route() {
  const hash = (location.hash || '#overview').slice(1);
  const main = document.getElementById('main');
  main.innerHTML = hash === 'overview' ? renderOverview() : renderTable(hash);
  renderNav(hash);
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
route();
</script>
</body>
</html>
"""

PURPOSES = {
    'usuarios': 'Cuentas, rol, XP, nivel derivado, racha y saldo virtual BG.',
    'cursos': 'Rutas de aprendizaje (5 niveles educativos).',
    'lecciones': 'Contenido educativo asociado a cada curso.',
    'progreso_lecciones': 'Avance de cada usuario por lección.',
    'preguntas': 'Preguntas de los cuestionarios de cada lección.',
    'respuestas_usuario': 'Respuestas seleccionadas y resultado.',
    'partidos': 'Partidos disponibles para consulta o simulación.',
    'simulaciones': 'Prácticas realizadas con saldo virtual.',
    'misiones': 'Misiones diarias disponibles y recompensas.',
    'usuario_misiones': 'Progreso y reclamo de misiones por usuario.',
    'logros': 'Logros y condiciones para obtenerlos.',
    'usuario_logros': 'Logros obtenidos por cada usuario.',
    'chatbot_sesiones': 'Consultas al asistente BetGo.',
    'configuracion': 'Parámetros generales del sistema.',
}


def table_info(conn, name):
    cols = []
    for cid, cname, ctype, notnull, dflt, pk in conn.execute(f'PRAGMA table_info({name})'):
        cols.append({'name': cname, 'type': ctype, 'notnull': bool(notnull), 'pk': bool(pk), 'unique': False, 'fk': None})
    for fk in conn.execute(f'PRAGMA foreign_key_list({name})'):
        # fk: (id, seq, table, from, to, on_update, on_delete, match)
        for c in cols:
            if c['name'] == fk[3]:
                c['fk'] = fk[2]
    for idx in conn.execute(f'PRAGMA index_list({name})'):
        # idx: (seq, name, unique, origin, partial)
        if idx[2] and idx[3] == 'u':
            for ic in conn.execute(f'PRAGMA index_info({idx[1]})'):
                for c in cols:
                    if c['name'] == ic[2]:
                        c['unique'] = True
    rows = [dict(zip([c['name'] for c in cols], r)) for r in conn.execute(f'SELECT * FROM {name}')]
    return {'name': name, 'columns': cols, 'rows': rows, 'purpose': PURPOSES.get(name, '')}


def main():
    if not os.path.exists(DB_PATH):
        raise SystemExit('Falta db/betgo.sqlite — ejecuta antes: python tools/init_db.py')
    conn = sqlite3.connect(DB_PATH)
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    tables = [table_info(conn, n) for n in names]
    relations = [
        {'from_table': t['name'], 'from_col': c['name'], 'to_table': c['fk']}
        for t in tables for c in t['columns'] if c['fk']
    ]
    data = {'file': 'db/betgo.sqlite', 'tables': tables, 'relations': relations}
    os.makedirs(OUT_DIR, exist_ok=True)
    html = HTML_TEMPLATE.replace('__DATA__', json.dumps(data, ensure_ascii=False))
    with open(OUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Visor generado:', OUT_HTML)
    print('Tablas:', len(tables), '| relaciones:', len(relations))


if __name__ == '__main__':
    main()
