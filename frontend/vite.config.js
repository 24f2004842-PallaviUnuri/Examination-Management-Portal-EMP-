// import { fileURLToPath, URL } from 'node:url'

// import { defineConfig } from 'vite'
// import vue from '@vitejs/plugin-vue'
// import vueDevTools from 'vite-plugin-vue-devtools'

// // https://vite.dev/config/
// export default defineConfig({
//   plugins: [
//     vue(),
//     vueDevTools(),
//   ],
//   resolve: {
//     alias: {
//       '@': fileURLToPath(new URL('./src', import.meta.url)),
//     },
//   },
// })


// import { defineConfig, searchForWorkspaceRoot } from 'vite'
// import vue from '@vitejs/plugin-vue'

// export default defineConfig({
//   plugins: [vue()],

//   server: {
//     fs: {
//       allow: [
//         searchForWorkspaceRoot(process.cwd())
//       ]
//     }
//   }
// })

// import { defineConfig } from 'vite'
// import vue from '@vitejs/plugin-vue'
// import { fileURLToPath } from 'node:url'

// const projectRoot = fileURLToPath(new URL('../', import.meta.url))

// export default defineConfig({
//   plugins: [vue()],

//   server: {
//     fs: {
//       allow: [projectRoot]
//     }
//   }
// })



import { defineConfig, searchForWorkspaceRoot } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
    plugins: [vue()],

    // 1. Configure path aliases
    resolve: {
        alias: {
            '@': fileURLToPath(new URL('./src', import.meta.url))
        }
    },

    // 2. Configure filesystem access
    server: {
        fs: {
            allow: [
                searchForWorkspaceRoot(process.cwd())
            ]
        },
        watch: {
      usePolling: true,
      interval: 1000,
    }
    }
})


