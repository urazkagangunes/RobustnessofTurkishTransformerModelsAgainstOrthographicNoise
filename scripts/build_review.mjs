// Optional Excel presentation of the public file. Never read the private key.
import fs from 'node:fs/promises';
import path from 'node:path';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const input = process.argv[2] ?? 'data/fsmtsad_v2/review_blind.csv';
const target = process.argv[3] ?? 'outputs/kor-denetim-v2/duygu_denetimi.xlsx';
const name = 'Denetim';
const source = await Workbook.fromCSV(await fs.readFile(input, 'utf8'), { sheetName: 'Source' });
const [fields, ...rows] = source.worksheets.getItem('Source').getUsedRange(true).values;
if (fields.join(',') !== 'text,label,notes,item_id' || !rows.length ||
    rows.some(([text, label, notes, id]) => !text || label || notes || !id)) {
  throw new Error('Expected the blank, single-text audit template');
}
const book = Workbook.create();
const sheet = book.worksheets.add(name);
const end = rows.length + 1;
const data = rows.map(([text, , , id]) => [String(text).startsWith('=') ? "'" + text : text, null, null, id]);
const full = sheet.getRange(`A1:D${end}`);
full.values = [fields, ...data];
sheet.showGridLines = false;
sheet.freezePanes.freezeRows(1);
const font = { name: 'Helvetica Neue', size: 10, color: '#233B50' };
full.format.font = font;
full.format.verticalAlignment = 'center';
sheet.getRange('A1:D1').format = {
  fill: '#233B50', font: { ...font, bold: true, color: '#FFFFFF' },
  horizontalAlignment: 'center', verticalAlignment: 'center', rowHeight: 24,
  borders: { insideVertical: { style: 'thin', color: '#FFFFFF' } },
};
for (const [i, width] of [675, 120, 210, 149].entries()) {
  sheet.getRangeByIndexes(0, i, end, 1).format.columnWidthPx = width;
}
const body = sheet.getRange(`A2:D${end}`);
body.format.rowHeight = 24;
body.format.borders = { insideHorizontal: { style: 'thin', color: '#DBE3EA' } };
sheet.getRange(`A2:A${end}`).format.wrapText = true;
sheet.getRange(`C2:C${end}`).format.wrapText = true;
const labels = sheet.getRange(`B2:B${end}`);
labels.format.fill = '#FFF2CC';
labels.format.horizontalAlignment = 'center';
labels.dataValidation = { rule: { type: 'list', values: ['negative', 'neutral', 'positive', 'uncertain'] } };
sheet.getRange(`D2:D${end}`).format.font = { ...font, color: '#657687' };
for (const [index, [text]] of data.entries()) {
  const lines = String(text).split('\n').reduce((n, part) => n + Math.max(1, Math.ceil(part.length / 83)), 0);
  if (lines > 1) sheet.getRangeByIndexes(index + 1, 0, 1, 4).format.rowHeight = 15 * lines + 8;
}
book.recalculate();
const view = await book.inspect({ kind: 'table', range: name + '!A1:D4', include: 'values,formulas',
                                  tableMaxRows: 4, tableMaxCols: 4, tableMaxCellChars: 40 });
console.log(view.ndjson);
const check = await book.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!',
                                   options: { useRegex: true, maxResults: 5 } });
console.log(check.ndjson);
const image = await book.render({ sheetName: name, range: 'A1:D9', scale: 1, format: 'png' });
await fs.mkdir('results/label_audit_workbook', { recursive: true });
await fs.writeFile('results/label_audit_workbook/blind_preview.png', new Uint8Array(await image.arrayBuffer()));
await fs.mkdir(path.dirname(target), { recursive: true });
const file = await SpreadsheetFile.exportXlsx(book);
const staging = 'results/label_audit_workbook/blank.xlsx';
await file.save(staging);
await fs.copyFile(staging, target, fs.constants.COPYFILE_EXCL);
