import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            redirect: '/cashier'
        },
        {
            path: '/cashier',
            name: 'cashier',
            component: () => import('../views/CashierView.vue')
        },
        {
            path: '/tables',
            name: 'tables',
            component: () => import('../views/TablesView.vue')
        },
        {
            path: '/products',
            name: 'products',
            component: () => import('../views/ProductsView.vue')
        },
        {
            path: '/members',
            name: 'members',
            component: () => import('../views/MembersView.vue')
        },
        {
            path: '/stats',
            name: 'stats',
            component: () => import('../views/StatsView.vue')
        }
    ]
})

export default router
