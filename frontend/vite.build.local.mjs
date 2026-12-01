// 备用构建配置：用于不允许 Node 派生子进程（esbuild 会被拦截）的环境。
// 用法：node node_modules/vite/bin/vite.js build --config vite.build.local.mjs --configLoader runner
// 常规环境请直接用 `npm run build`（vite.config.js）。
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 纯 JS 替换 process.env.NODE_ENV，避免依赖 esbuild 完成 define 替换
function replaceNodeEnv() {
  return {
    name: 'local-replace-node-env',
    enforce: 'pre',
    transform(code) {
      if (typeof code === 'string' && code.includes('process.env.NODE_ENV')) {
        return { code: code.replace(/process\.env\.NODE_ENV/g, '"production"'), map: null }
      }
      return null
    },
  }
}

export default defineConfig({
  root: fileURLToPath(new URL('.', import.meta.url)),
  plugins: [replaceNodeEnv(), vue()],
  base: './',
  esbuild: false,
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  build: {
    outDir: '../backend/static/app',
    emptyOutDir: true,
    target: 'esnext',
    minify: false,
  },
})
