import {FileBlob, PresentationFile} from "file:///C:/Users/S/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
const templ="C:/Users/S/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-operating-review/assets/reference.pptx";
const pres=await PresentationFile.importPptx(await FileBlob.load(templ));
console.log("layouts", (await pres.inspect({kind:"layout",maxChars:200})).ndjson, "masters",pres.masters.items.length);
for(const i of [0,1,2,14,30]){
  let sl=pres.slides.items[i];console.log("source",i+1,sl.shapes.items.map(x=>[x.id,x.name,x.text.toString().slice(0,20),x.frame ?? x.position]));
}
console.log('prototype',Object.getOwnPropertyNames(Object.getPrototypeOf(pres.slides.items[0])));