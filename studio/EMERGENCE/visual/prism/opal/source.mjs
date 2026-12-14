import {src as film} from '../film/source.mjs';
import {readFileSync} from 'node:fs';
const opal=readFileSync(new URL('opal.glsl',import.meta.url),'utf8');
const files={...film.files};
files['cut.glsl']=files['cut.glsl'].replace('uniform sampler2D prior;',opal+'\nuniform sampler2D prior;')
 .replace(' if(arc.z>=0.){',' current=facets(current,x);\n if(arc.z>=0.){');
if(!files['cut.glsl'].includes('current=facets('))throw Error('film grade has changed');
export const src={...film,files};
