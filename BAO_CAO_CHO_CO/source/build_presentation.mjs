import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SOURCE = path.dirname(fileURLToPath(import.meta.url));
const REPORT = path.dirname(SOURCE);
const ROOT = path.dirname(REPORT);
const RUNTIME = process.env.RESEARCH_RUNTIME ?? 'C:/Users/sorry/.cache/codex-runtimes/codex-primary-runtime/dependencies';
const SKILL = process.env.PRESENTATION_SKILL ?? 'C:/Users/sorry/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations';
process.env.RUNTIME_NODE_MODULES = path.join(RUNTIME, 'node', 'node_modules');
const require = createRequire(path.join(RUNTIME, 'node', 'package.json'));
const { Presentation, PresentationFile } = await import(pathToFileURL(require.resolve('@oai/artifact-tool')).href);
const { resolvePresentationFont, applyPresentationChartFont, finalizePresentation } = await import(pathToFileURL(path.join(SKILL, 'container_tools/artifact_tool_utils.mjs')).href);
const BUILD = path.join(ROOT, '_audit', 'presentation_build');
const read = async relative => JSON.parse(await fs.readFile(path.join(ROOT, relative), 'utf8'));
const source = await read('duckworth_reproduction/outputs/lda_control/reproduction_review.json');
const result = await read('duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json');
const audit = await read('duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/independent_audit.json');
if (!source.approximately_reproduced_public_code_lda || !result.confirmation_gain_passed || !audit.confirmation_gain_passed) throw Error('Required research conclusions are not verified');
const lpRecords = JSON.parse(execFileSync(path.join(RUNTIME, 'python/python.exe'), ['-c',
  'import csv,json,sys\nwith open(sys.argv[1], newline="", encoding="utf-8-sig") as stream:\n print(json.dumps(list(csv.DictReader(stream))))',
  path.join(ROOT, 'lp_mine_reproduction/outputs_temporal_legacy_cohort/summary.csv')], { encoding: 'utf8' }));
const lp = Object.fromEntries(Object.entries(lpRecords[0]).map(([key, value]) => [key, Number(value)]));
if (lp.threshold !== .1 || lp.users !== 39 || lp.patterns !== 164) throw Error('LP cohort changed');
const metrics = source.source_seed_1_recomputed_metrics;
const facts = {
  baseline_v: metrics.v_measure, baseline_h: metrics.homogeneity, baseline_c: metrics.completeness,
  individual_v: result.batches.reduce((sum, batch) => sum + batch.source_single_mean_v, 0) / result.batches.length,
  improved_v: result.mean_v.local_word_graph, consensus_v: result.mean_v.source_consensus,
  global_v: result.mean_v.global_bandwidth, gain: result.paired_batch_differences.source_consensus.mean,
  ci_low: result.paired_batch_differences.source_consensus.lower, ci_high: result.paired_batch_differences.source_consensus.upper,
  lp_symbolic: lp.certified_symbolic_predictability, lp_temporal: lp.certified_temporal_predictability,
};
const format = value => value.toFixed(5).replace('.', ',');
const expand = text => text.replace(/\{\{(\w+)\}\}/g, (_, key) => {
  if (!(key in facts)) throw Error(`Unknown fact ${key}`);
  return format(facts[key]);
});
const slides = JSON.parse(expand(await fs.readFile(path.join(SOURCE, 'slides.json'), 'utf8')));
const font = resolvePresentationFont({ fontFamily: 'Arial' });
const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const tableSlides = [], chartSlides = [];
const colors = { ink: '#1B282D', muted: '#56616A', green: '#15745C', blue: '#356B92', line: '#D7DFE1', pale: '#F0F5F4' };

function textbox(slide, text, x, y, width, height, size = 28, color = colors.ink, bold = false) {
  const shape = slide.shapes.add({ geometry: 'textbox', position: { left: x, top: y, width, height }, fill: 'none', line: { fill: 'none', width: 0 } });
  shape.text = text;
  shape.text.style = { typeface: font, fontSize: size, color, bold, autoFit: 'none', verticalAlignment: 'middle' };
  return shape;
}

function makeTable(slide, rows, number) {
  const widths = rows[0].length === 2 ? [340, 812] : [330, 425, 397];
  const height = Math.min(426, rows.length * 74);
  const table = slide.tables.add({ rows: rows.length, columns: rows[0].length, left: 64, top: 174, width: 1152, height, columnWidths: widths, values: rows });
  table.borders.assign({ fill: colors.line, width: .8, style: 'solid' });
  for (let r = 0; r < rows.length; r++) {
    table.rows[r].height = height / rows.length;
    for (let c = 0; c < rows[0].length; c++) {
      const cell = table.getCell(r, c);
      cell.fill = r === 0 ? colors.green : r % 2 ? '#FFFFFF' : colors.pale;
      cell.text.style = { typeface: font, fontSize: r === 0 ? 25 : 24, color: r === 0 ? '#FFFFFF' : colors.ink, bold: r === 0, autoFit: 'none' };
    }
  }
  tableSlides.push(number);
}

async function addImage(slide, name, x, y, width, height) {
  slide.images.add({ blob: new Uint8Array(await fs.readFile(path.join(REPORT, 'assets', name))), contentType: 'image/png', fit: 'contain', position: { left: x, top: y, width, height }, alt: `Hình nguồn Duckworth: ${name}` });
}

await fs.mkdir(BUILD, { recursive: true });
for (let index = 0; index < slides.length; index++) {
  const item = slides[index];
  const slide = presentation.slides.add();
  slide.background.fill = '#FFFFFF';
  const number = index + 1;
  if (item.layout === 'cover') {
    textbox(slide, item.title, 64, 95, 1152, 220, 56, colors.ink, true);
    textbox(slide, item.subtitle, 64, 330, 1152, 72, 34, colors.green);
    textbox(slide, item.body.join('\n'), 64, 460, 1152, 104, 29, colors.muted);
  } else {
    textbox(slide, item.title, 64, 34, 1152, 114, 43, colors.ink, true);
    if (item.table) {
      makeTable(slide, item.table, number);
    } else if (item.layout === 'batches') {
      const rows = [['Seed nguồn', 'LDA đồng thuận', 'Graphlet V7'], ...result.batches.map(batch => [
        `${batch.seeds[0]}–${batch.seeds.at(-1)}`, format(batch.source_consensus.v_measure), format(batch.local_word_graph.v_measure),
      ])];
      makeTable(slide, rows, number);
    } else if (item.layout === 'chart') {
      const chart = slide.charts.add('bar', {
        position: { left: 90, top: 177, width: 1110, height: 405 },
        categories: ['LDA, 40 fit', 'LDA đồng thuận', 'Graphlet V7'],
        series: [{ name: 'V-measure', values: [facts.individual_v, facts.consensus_v, facts.improved_v].map(value => Number(value.toFixed(5))),
          points: [{ idx: 0, fill: '#8B9FAE' }, { idx: 1, fill: colors.blue }, { idx: 2, fill: colors.green }], valuesFormatCode: '0.00000' }],
        barOptions: { direction: 'column', grouping: 'clustered', gapWidth: 110 },
        hasLegend: false, dataLabels: { showValue: true, position: 'outEnd', numberFormatCode: '0.00000', textStyle: { fontSize: 24, fill: colors.ink } },
        xAxis: { textStyle: { fontSize: 24, fill: colors.ink } },
        yAxis: { min: 0, max: 1, majorUnit: .2, numberFormatCode: '0.0', textStyle: { fontSize: 22, fill: colors.muted } },
        chartFill: '#FFFFFF', plotAreaFill: '#FFFFFF',
      });
      applyPresentationChartFont(chart, { fontFamily: font, fontSize: 24 });
      chartSlides.push(number);
    } else if (item.layout === 'relations') {
      const images = ['qdc.png', 'qtc.png', 'tpcc.png'];
      for (let col = 0; col < 3; col++) {
        await addImage(slide, images[col], 64 + col * 389, 174, 358, 273);
        textbox(slide, item.body[col], 64 + col * 389, 470, 358, 110, 28, colors.ink, true);
      }
    } else if (item.image) {
      await addImage(slide, item.image, 660, 185, 556, 374);
      const gap = Math.min(112, 392 / item.body.length);
      item.body.forEach((text, i) => textbox(slide, text, 64, 180 + i * gap, 560, gap - 6, 28));
    } else {
      const gap = 104;
      item.body.forEach((text, i) => textbox(slide, `${i + 1}. ${text}`, 64, 174 + i * gap, 1152, 94, 30));
    }
    if (item.note) textbox(slide, item.note, 64, 605, 1152, 45, 22, colors.green);
  }
  textbox(slide, `Nguồn: ${item.source}`, 64, 661, 1090, 43, 15, colors.muted);
  textbox(slide, String(number).padStart(2, '0'), 1170, 664, 50, 30, 18, colors.muted);
  slide.speakerNotes.textFrame.setText(`${item.notes}\n\nNguồn kiểm tra: ${item.source}`);
}

const candidatePath = path.join(BUILD, 'candidate.pptx');
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);
const finalPath = path.join(REPORT, process.env.REPORT_PPTX_NAME ?? 'BAO_CAO_NGHIEN_CUU.pptx');
const finalized = await finalizePresentation({
  workspaceDir: ROOT, candidatePath, finalPath,
  pythonExecutable: path.join(RUNTIME, 'python', 'python.exe'),
  integrityValidatorPath: path.join(SKILL, 'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath: path.join(SKILL, 'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs: ['--expected-slide-size-emu', '12192000,6858000', '--validate-bullet-geometry', '--validate-heading-fit',
    ...tableSlides.flatMap(number => ['--require-native-table-slide', String(number)])],
  explicitTotalSlideCount: slides.length,
  requiredNativeTableOwnerSlides: tableSlides,
  requiredNativeChartOwnerSlides: chartSlides,
  materializeLiteralChartWorkbooks: true,
  fontPolicy: { basis: 'design', families: [font] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD, 'validation.json'),
});
await fs.writeFile(path.join(BUILD, 'facts.json'), JSON.stringify({ facts, batches: result.batches.map(({ seeds, source_consensus, local_word_graph }) => ({ seeds, source_consensus, local_word_graph })), slide_count: slides.length }, null, 2));
const markdown = ['# Kịch bản trình bày với cô', '', 'Lời trình bày được sinh từ cùng nội dung với PowerPoint. Đọc hiểu chi tiết nằm ở hai tài liệu 01 và 02; kết quả thực nghiệm gắn với các file nguồn ở cuối từng mục.', '',
  ...slides.flatMap((item, i) => [`## Slide ${i + 1}: ${item.title.replace(/\n/g, ' ')}`, '', item.notes, '', `Căn cứ: ${item.source}`, '']),
  '## Các câu hỏi cần tự trả lời', '',
  '1. Không giám sát ở khâu nào? Bước học hoạt động không dùng nhãn; K, clip và bộ tri giác vẫn có giả định.',
  '2. Vì sao không chọn LP-Mine? Pipeline chạy được nhưng chưa xác nhận cohort/protocol gốc và lợi ích lọc CV.',
  '3. Đã chạy Rashidi chưa? Mới có ví dụ khái niệm, chưa FPAM/HAM/AAM đầy đủ.',
  '4. V-measure 0,69794 nghĩa là gì? Mức phù hợp phân hoạch với nhãn tham chiếu, không phải accuracy 69,794%.',
  '5. Cải tiến mới ở đâu? Thay bước phân nhóm graphlet và kiểm chứng lợi ích trên nguồn; phân cụm phổ là thuật toán đã có.',
  '6. Tại sao không xóa V1–V6? Chúng là kết quả âm có giá trị giải thích quá trình chọn V7.',
  '7. Seed mới có phải dữ liệu mới? Không. Cùng corpus đã được xem trong phát triển, nên chưa có kết luận tổng quát.',
  '8. Bandwidth cục bộ có cần thiết không? Chưa chứng minh, vì đối chứng toàn cục còn cao hơn.',
  '9. Vì sao số clip ở hai bảng khác nhau? Bảng tái lập theo posterior của nguồn; bảng cải tiến chấm toàn bộ 493 clip.',
  '10. File nào là bằng chứng cuối? Xem danh mục 03, kết quả model, audit độc lập và goal_completion_review.json.', '',
].join('\n');
await fs.writeFile(path.join(REPORT, '04_KICH_BAN_TRINH_BAY_VA_QA.md'), markdown, 'utf8');
const previews = path.join(BUILD, 'previews');
await fs.mkdir(previews, { recursive: true });
for (let i = 0; i < presentation.slides.items.length; i++) {
  const slide = presentation.slides.items[i];
  const png = await presentation.export({ slide, format: 'png', scale: 1 });
  await fs.writeFile(path.join(previews, `slide-${String(i + 1).padStart(2, '0')}.png`), new Uint8Array(await png.arrayBuffer()));
}
console.log(JSON.stringify({ finalPath, slides: slides.length, previews, finalized }, null, 2));
