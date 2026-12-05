// Convierte el HTML del informe a PDF con Chromium (Playwright).  Uso: node informe/a_pdf.js informe.html informe.pdf
const {chromium} = require("playwright");
const path = require("path");
(async () => {
  const [, , inp, out] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto("file://" + path.resolve(inp), {waitUntil: "load"});
  await p.pdf({path: out, format: "A4", preferCSSPageSize: true, printBackground: true});
  await b.close();
  console.log("PDF:", out);
})();
