// 最初の画面の背景: 灰色の濃淡が布のようにゆっくりうねる（Paper Shaders・Apache-2.0）
// WebGL が無ければ CSS の暗い灰色のまま。動きを減らす設定では止まった絵にする。
import { ShaderMount, getShaderColorFromString as c, meshGradientFragmentShader } from './paper-shaders.js';

const el = document.querySelector('.t-shader');
const colors = ['#0e0e0f', '#2c2b29', '#6b665e', '#161617', '#9a948a', '#1f1e1d'];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

new ShaderMount(el, meshGradientFragmentShader, {
  u_colors: colors.map(c), u_colorsCount: colors.length,
  u_distortion: 0.9, u_swirl: 0.25, u_grainMixer: 0.15, u_grainOverlay: 0.1,
  u_fit: 2, u_scale: 0.7, u_rotation: 0, u_offsetX: 0, u_offsetY: 0, u_originX: 0.5, u_originY: 0.5, u_worldWidth: 0, u_worldHeight: 0,
}, { alpha: false, antialias: false, premultipliedAlpha: false }, still ? 0 : 0.25, 8000, 1, 1920 * 1080);
