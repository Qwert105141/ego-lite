const fs=require('fs'),vm=require('vm');const D=__dirname+'/web/';const read=f=>fs.readFileSync(D+f,'utf8');
vm.runInThisContext(['models.js','props.js','props2.js','data.js','arsenal.js','army.js','forces.js'].map(read).join('\n')+';globalThis.DATA=DATA;globalThis.MDL=MDL');
