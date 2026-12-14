import {src as film} from '../film/source.mjs';
import {readFileSync} from 'node:fs';
const veil=readFileSync(new URL('veil.glsl',import.meta.url),'utf8');
const files={...film.files};
const cut=files['cut.glsl'].replace('uniform sampler2D prior;',veil+'\nuniform sampler2D prior;')
 .replace(/ current\*=mix\(vec3.*tint\);/,' current=illuminate(current,x);')
 .replace('vec2 p=camera((2.*gl_FragCoord.xy-res)/res.y);','vec2 screen=(2.*gl_FragCoord.xy-res)/res.y;vec2 p=camera(vec2(abs(screen.x),screen.y));');
if(!cut.includes('illuminate(current,x)')||!cut.includes('abs(screen.x)'))throw Error('film hooks changed');
files['cut.glsl']=cut;
export const src={...film,files,arrange:film.arrange.replace("gl.uniform1i(loc('prior')","gl.uniform1f(loc('lighten'),window.lighten??.23);gl.uniform1i(loc('prior')")};
