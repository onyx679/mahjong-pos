<script setup>
import { ref, onMounted } from 'vue'
import { useCartStore } from '@/stores/cart'
import { useScanner } from '@/composables/useScanner'
import api from '@/api'
import { ElMessage } from 'element-plus'

import PaymentDialog from '@/components/PaymentDialog.vue'

const cart = useCartStore()
const currentOrder = ref(null)
const showPayment = ref(false)

const products = ref([])
const categories = ref([])
const activeCategory = ref(null)

const fetchCategories = async () => {
  categories.value = await api.get('/products/categories')
}

const fetchProducts = async (catId = null) => {
  activeCategory.value = catId
  products.value = await api.get('/products/', { params: { category_id: catId } })
}

// 扫码枪处理 (用于零售扫码加购)
const { buffer } = useScanner(async (barcode) => {
  // 如果支付窗口开着，不在这里处理（PaymentDialog 自带 scanner 逻辑）
  if (showPayment.value) return
  
  try {
    const product = await api.get(`/products/barcode/${barcode}`)
    cart.addItem(product)
    ElMessage.success(`添加: ${product.name}`)
  } catch (e) {}
})

// 会员查询
const memberPhone = ref('')
const searchMember = async () => {
  if (!memberPhone.value) return
  const member = await api.get(`/members/phone/${memberPhone.value}`)
  cart.member = member
  ElMessage.success(`欢迎会员: ${member.name}`)
}

// 结账第一步：创建订单并弹出支付窗

const checkout = async () => {
  if (cart.items.length === 0) return ElMessage.warning('购物车是空的')
  
  try {
    const orderData = {
      type: 'retail',
      member_id: cart.member?.id,
      items: cart.items.map(i => ({
        product_id: i.id,
        name: i.name,
        barcode: i.barcode,
        price: i.price,
        quantity: i.quantity
      }))
    }
    
    currentOrder.value = await api.post('/orders/retail', orderData)
    showPayment.value = true
  } catch (e) {}
}

const onPaymentSuccess = () => {
  cart.clear()
  memberPhone.value = ''
  fetchProducts(activeCategory.value)
}


onMounted(() => {
  fetchCategories()
  fetchProducts()
})
</script>

<template>
  <div class="cashier-container">
    <el-row :gutter="20">
      <!-- 左侧：商品选择区 -->
      <el-col :span="16">
        <el-card class="product-selection">
          <div class="category-tabs">
            <el-button 
              :type="activeCategory === null ? 'primary' : ''" 
              @click="fetchProducts(null)"
            >全部</el-button>
            <el-button 
              v-for="c in categories" 
              :key="c.id"
              :type="activeCategory === c.id ? 'primary' : ''"
              @click="fetchProducts(c.id)"
            >{{ c.name }}</el-button>
          </div>
          
          <div class="product-grid">
            <el-card 
              v-for="p in products" 
              :key="p.id" 
              class="product-item" 
              shadow="hover"
              @click="cart.addItem(p)"
            >
              <div class="p-name">{{ p.name }}</div>
              <div class="p-price">￥{{ p.sale_price.toFixed(2) }}</div>
              <div class="p-stock">库存: {{ p.stock }}</div>
            </el-card>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：购物车与结算 -->
      <el-col :span="8">
        <el-card class="cart-panel">
          <template #header>
            <div class="cart-header">
               <span>购物车 ({{ cart.items.length }} 件)</span>
               <el-button link type="danger" @click="cart.clear">清空</el-button>
            </div>
          </template>

          <div class="cart-list">
             <div v-for="item in cart.items" :key="item.id" class="cart-item">
                <div class="item-info">
                   <div class="name">{{ item.name }}</div>
                   <div class="price">￥{{ item.price.toFixed(2) }} x {{ item.quantity }}</div>
                </div>
                <el-button-group>
                  <el-button size="small" icon="Minus" @click="item.quantity > 1 ? item.quantity-- : cart.removeItem(item.id)" />
                  <el-button size="small" icon="Plus" @click="item.quantity++" />
                </el-button-group>
             </div>
          </div>

          <div class="member-box">
             <el-input v-model="memberPhone" placeholder="输入手机号识别会员" style="width: 200px">
                <template #append>
                  <el-button icon="Search" @click="memberPhone ? searchMember() : null" />
                </template>
             </el-input>
             <div v-if="cart.member" class="member-info">
                已关联：{{ cart.member.name }} ({{ cart.member.discount }}%)
             </div>
          </div>

          <div class="checkout-footer">
             <div class="total-line">
                <span>总计：</span>
                <span class="price">￥{{ cart.totalPrice.toFixed(2) }}</span>
             </div>
             <div v-if="cart.member" class="total-line discount">
                <span>会员价：</span>
                <span class="price">￥{{ cart.payPrice.toFixed(2) }}</span>
             </div>
             <el-button type="primary" size="large" block style="width: 100%; margin-top: 20px" @click="checkout">
                去结算
             </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <PaymentDialog 
      v-model="showPayment" 
      :order="currentOrder" 
      @success="onPaymentSuccess" 
    />
  </div>
</template>


<style scoped>
.cashier-container {
  height: calc(100vh - 100px);
}
.product-selection {
  height: 100%;
  display: flex;
  flex-direction: column;
}
.category-tabs {
  margin-bottom: 20px;
  overflow-x: auto;
  white-space: nowrap;
}
.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 15px;
  overflow-y: auto;
}
.product-item {
  cursor: pointer;
  text-align: center;
}
.p-name {
  font-weight: bold;
  font-size: 14px;
  margin-bottom: 5px;
  height: 40px;
  overflow: hidden;
}
.p-price {
  color: #f56c6c;
  font-size: 16px;
}
.p-stock {
  font-size: 12px;
  color: #909399;
}

.cart-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
}
.cart-list {
  flex: 1;
  overflow-y: auto;
  min-height: 300px;
}
.cart-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}
.item-info .name {
  font-size: 14px;
}
.item-info .price {
  font-size: 12px;
  color: #f56c6c;
}

.member-box {
  margin: 20px 0;
  padding: 15px 0;
  border-top: 1px dashed #dcdfe6;
}
.member-info {
  margin-top: 10px;
  font-size: 12px;
  color: #67c23a;
}

.total-line {
  display: flex;
  justify-content: space-between;
  font-size: 18px;
  margin-bottom: 10px;
}
.total-line .price {
  font-weight: bold;
  color: #f56c6c;
}
.discount {
  color: #67c23a;
  font-size: 16px;
}
</style>
