import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  base: '/',
  build: {
    outDir: '../backend/dist', // 相对于项目根目录，将构建输出到根目录下的dist文件夹（或者按你的目录结构调整）
    assetsDir: 'assets', // 静态资源目录
    emptyOutDir: true,   // 构建前清空输出目录
  },
  resolve:{
    alias:{
      "@":path.resolve(__dirname,'./src')
    }
  },
  server: {
    host: '0.0.0.0', // 监听所有 IP
    port: 10099,       // 指定端口（可选）
    hmr: {overlay:false}
  }
})
