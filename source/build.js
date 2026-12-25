// Builds ../index.html and ../media/app.js from the files in this folder.
import {readFileSync,writeFileSync} from 'node:fs';
import {buildSync} from 'esbuild';
buildSync({entryPoints:['app.js'],bundle:true,minify:true,outfile:'../media/app.js',logLevel:'info'});
let page=readFileSync('page.html','utf8')
  .replace('%%HEAD%%',()=>readFileSync('head.json','utf8'))
  .replace('%%MODEL%%','window.BINURL="media/avatar.bin"')
  .replace('<script>%%JS%%</script>','<script src="media/app.js"></script>')
  .replace(/%%([\w.]+)%%/g,'media/$1')
  .replace('<meta name="theme-color"','<link rel="preload" href="media/f.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="media/app.js" as="script"><meta name="theme-color"');
writeFileSync('../index.html',page);
