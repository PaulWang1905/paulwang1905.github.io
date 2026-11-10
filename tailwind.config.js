// Backup of the Tailwind v3 / daisyUI 4 setup. Not read since the upgrade to
// Tailwind v4 / daisyUI 5 (2026-11-10): configuration now lives in
// src/styles.css (@plugin, @source).
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./docs/**/*.html",
    "./docs/page/*.html",
    "./docs/post/*.html",
  ],
  safelist: [], // Add safelisted classes here if needed
  theme: {
    extend: {
      
    },
  },
  plugins: [
    
    require('@tailwindcss/typography'),
    require('daisyui'),
  ],
  daisyui: {
    themes: ["winter", "dark"], // winter = default (light), dark = toggle target
  },
};
