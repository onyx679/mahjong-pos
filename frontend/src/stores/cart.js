import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useCartStore = defineStore('cart', () => {
    const items = ref([])
    const member = ref(null)

    const totalPrice = computed(() => {
        return items.value.reduce((sum, item) => sum + item.price * item.quantity, 0)
    })

    // 计算折后价（如果有关联会员）
    // 优先使用商品级会员价，没有会员价的商品再按全局折扣
    const payPrice = computed(() => {
        if (!member.value) return totalPrice.value
        const discount = member.value.discount / 100.0
        return items.value.reduce((sum, item) => {
            const unitPrice = item.member_price != null ? item.member_price : item.price * discount
            return sum + unitPrice * item.quantity
        }, 0)
    })

    const addItem = (product) => {
        const existing = items.value.find(i => i.id === product.id)
        if (existing) {
            existing.quantity++
        } else {
            items.value.push({
                id: product.id,
                name: product.name,
                barcode: product.barcode,
                price: product.sale_price,
                member_price: product.member_price,
                quantity: 1
            })
        }
    }

    const removeItem = (id) => {
        const index = items.value.findIndex(i => i.id === id)
        if (index > -1) items.value.splice(index, 1)
    }

    const clear = () => {
        items.value = []
        member.value = null
    }

    return {
        items,
        member,
        totalPrice,
        payPrice,
        addItem,
        removeItem,
        clear
    }
})
