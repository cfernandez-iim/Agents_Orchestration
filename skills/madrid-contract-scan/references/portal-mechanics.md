# Portal mechanics

Everything here was established against the live site. It saves a round of
rediscovery, but the portal is a Drupal install that gets redeployed — if a
selector or field id below doesn't match what you see, trust the page and update
this file's assumptions in your head rather than forcing the old one.

## Advanced search form fields

The form is `views-exposed-form-contratos-search-contratos-search`, method GET.
Its `action` points at `/antibot`, which is the antibot module's placeholder — it
gets rewritten once the page sees real human interaction. That's why the final
submit should be an actual click on the `Buscar` button rather than a scripted
`form.submit()`.

Field ids you need (all suffixed `--2`):

| Field | id |
|---|---|
| Fecha límite de presentación (desde) | `edit-fin-presentacion--2` |
| Tipo de contrato o encargo | `edit-tipo-contrato--2` |

`Tipo de contrato` option values: `1` Obras, `2` Concesión de obras,
`3` Concesión de servicios, `4` Suministro, **`5` Servicios**, `6` Gestión de
Servicios Públicos, `7` Administrativo Especial, `8` Patrimonial, `9` Otros.
Note that `3` and `6` also contain the word "servicios" — the one you want is `5`.

### Setting the date

The date input is a jQuery UI datepicker whose `dateFormat` is `dd-mm-yy`, i.e.
`11-08-2026`. Typing `11/08/2026` with the `type` action fails silently — the
slashes get stripped and you end up with `11082026`, which the form ignores.

The reliable move is the datepicker's own API, which formats correctly and fires
the events Drupal expects:

```js
jQuery('#edit-fin-presentacion--2').datepicker('setDate', new Date(2026, 7, 11));
jQuery('#edit-tipo-contrato--2').val('5').trigger('change');
```

Months are zero-based in `new Date`, so August is `7`.

Then click the blue `Buscar` button for real. Confirm afterwards that the
resulting URL contains `fin_presentacion=DD-MM-YYYY` and `tipo_contrato=5` — that
query string is your proof the filters actually applied, and it's what the harvest
step builds on.

## Harvesting all pages

Results paginate ten per page. Append `&page=N` (zero-based) to the current URL.
The page count is in the `Paginación` text (`1 de 11`) and the total in
`Filtrar (N resultados)`.

Two practical constraints shape the script:

- **Sequential fetches time out.** Eleven `await`ed fetches in one
  `javascript_tool` call blows the 45-second CDP limit. Fire them all with
  `Promise.all`, stash the result on `window`, return immediately, then poll.
- **`javascript_tool` blocks output containing query strings.** Returning raw
  `href`s or `outerHTML` from the results page trips a cookie/query-string guard
  and you get `[BLOCKED]`. Return `getAttribute('href')` (a clean path like
  `/contrato-publico/...`) rather than `.href`, and never echo the page URL.

Kick off the harvest:

```js
window.__scan = {done:false};
(async () => {
 try {
  const base = location.origin + location.pathname + location.search;
  const pages = await Promise.all(Array.from({length:11}, (_,p) =>
    fetch(base + '&page=' + p, {credentials:'same-origin'}).then(r => r.text())));
  const rows = [];
  pages.forEach(html => {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    [...doc.querySelectorAll('a')]
      .filter(a => (a.getAttribute('href')||'').startsWith('/contrato-publico/'))
      .forEach(a => {
        let n = a; while (n && !/Número expediente:/.test(n.textContent)) n = n.parentElement;
        const t = (n ? n.textContent : '').replace(/\s+/g,' ');
        const g = re => { const m = t.match(re); return m ? m[1].trim() : ''; };
        rows.push({
          h:  a.getAttribute('href'),
          ti: a.textContent.trim().replace(/\s+/g,' '),
          d:  g(/Fecha límite de presentación:\s*([\d\/]+)/),
          e:  g(/Número expediente:\s*(.*?)\s*Entidad Adjudicadora:/),
          en: g(/Entidad Adjudicadora:\s*(.*?)\s*Tipo de contrato:/),
          tc: g(/Tipo de contrato:\s*(.*?)\s*Fecha límite/)
        });
      });
  });
  window.__scan = {done:true, rows, err:null};
 } catch(e) { window.__scan = {done:true, rows:[], err:String(e)}; }
})();
'started'
```

Then wait a few seconds and poll `window.__scan.done`. Note there is **no minimum
title length filter** — an early version used `length > 25` and silently lost a
tender called `Codificación Clínica`.

Card fields are not wrapped in tidy per-field elements, which is why the script
walks up from the title link to the nearest ancestor containing
`Número expediente:` and regexes the flattened text. `.views-row` does not exist
on this view.

## Links

Detail pages live at `https://contratos-publicos.comunidad.madrid` +
`/contrato-publico/<slug>` — no query string needed, so the URLs in the output
file stay short and clean. Verify a few before writing the file:

```js
(await Promise.all(paths.map(p =>
  fetch(location.origin + p, {credentials:'same-origin'}).then(r => r.status)))).join(',')
```

## Reading results back out

`javascript_tool` truncates its return value around 1,500 characters. When you
need to inspect many records, slice the array and pull them in batches, or filter
down to the subset that needs human judgement rather than dumping everything.
Stashing intermediate arrays on `window` between calls works well and avoids
re-fetching.

## Sanity checks worth keeping

- Every harvested row should have `tc === 'Servicios'`. A non-Servicios row means
  the contract-type filter didn't take.
- Every row should have a non-empty deadline, expediente and entity. Empties mean
  the card structure changed and the regexes need revisiting.
- Harvested count should equal the portal's reported total.
