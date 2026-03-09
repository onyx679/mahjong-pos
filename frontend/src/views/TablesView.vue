<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import TableCard from '@/components/TableCard.vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const tables = ref([])
const loading = ref(false)

const fetchTables = async () => {
  loading.value = true
  tables.value = await api.get('/tables/')
  loading.value = false
}

// 1. 开台 logic
const showOpenDialog = ref(false)
const selectedTable = ref(null)
const openForm = ref({ member_id: null, remark: '' })
const handleOpen = (table) => {
  selectedTable.value = table
  openForm.value = { member_id: null, remark: '' }
  showOpenDialog.value = true
}
const confirmOpen = async () => {
  await api.post(`/tables/${selectedTable.value.id}/open`, openForm.value)
  ElMessage.success(`${selectedTable.value.name} 已开通`)
  showOpenDialog.value = false
  fetchTables()
}

// 2. 加消费 logic
const showConsumeDialog = ref(false)
const activeSessionId = ref(null)
const products = ref([])
const consumeForm = ref({ product_id: null, name: '', price: 0, quantity: 1 })

const handleDetail = async (table) => {
  selectedTable.value = table
  activeSessionId.value = table.current_session.session_id
  consumeForm.value = { product_id: null, name: '', price: 0, quantity: 1 }
  
  // 加载商品列表供选择
  if (products.value.length === 0) {
    products.value = await api.get('/products/')
  }
  showConsumeDialog.value = true
}

const selectProduct = (pId) => {
  const p = products.value.find(x => x.id === pId)
  if (p) {
    consumeForm.value.name = p.name
    consumeForm.value.price = p.sale_price
  }
}

const submitConsume = async () => {
  await api.post(`/tables/sessions/${activeSessionId.value}/consume`, consumeForm.value)
  ElMessage.success('记账成功')
  showConsumeDialog.value = false
  fetchTables()
}

import PaymentDialog from '@/components/PaymentDialog.vue'

// 3. 结账 logic
const showSettleDialog = ref(false)
const settleSummary = ref(null)
const currentOrder = ref(null)
const showPayment = ref(false)

const handleSettle = async (table) => {
  selectedTable.value = table
  activeSessionId.value = table.current_session.session_id
  settleSummary.value = await api.get(`/tables/sessions/${activeSessionId.value}/summary`)
  showSettleDialog.value = true
}

const goToPayment = async () => {
  try {
    currentOrder.value = await api.post(`/orders/table?session_id=${activeSessionId.value}`)
    showSettleDialog.value = false
    showPayment.value = true
  } catch (e) {}
}

const onPaymentSuccess = async () => {
  // 支付全额完成后，关闭场次
  await api.post(`/tables/sessions/${activeSessionId.value}/settle`)
  ElMessage.success('结算完成，桌台已释放')
  fetchTables()
}

const directRelease = async () => {
  // 零元场次直接退台，跳过支付
  await api.post(`/tables/sessions/${activeSessionId.value}/settle`)
  ElMessage.success('桌台已释放')
  showSettleDialog.value = false
  fetchTables()
}



onMounted(fetchTables)
</script>

<template>
  <div class="tables-view">
    <div class="header-actions">
      <h2>桌台实时状态</h2>
      <el-button icon="Refresh" @click="fetchTables">刷新</el-button>
    </div>

    <div v-loading="loading" class="table-grid">
      <el-row :gutter="20">
        <el-col v-for="t in tables" :key="t.id" :xs="24" :sm="12" :md="8" :lg="6">
          <TableCard 
            :table="t" 
            @open="handleOpen" 
            @detail="handleDetail" 
            @settle="handleSettle" 
          />
        </el-col>
      </el-row>
    </div>

    <!-- 开台弹窗 -->
    <el-dialog v-model="showOpenDialog" title="新开场次" width="400px">
       <el-form :model="openForm" label-width="80px">
          <el-form-item label="备注">
             <el-input v-model="openForm.remark" placeholder="如：自带零食、包夜等" />
          </el-form-item>
       </el-form>
       <template #footer>
          <el-button @click="showOpenDialog = false">取消</el-button>
          <el-button type="primary" @click="confirmOpen">确认开台</el-button>
       </template>
    </el-dialog>

    <!-- 加消费弹窗 -->
    <el-dialog v-model="showConsumeDialog" title="增加消费项目" width="450px">
       <el-form :model="consumeForm" label-width="80px">
          <el-form-item label="快速选品">
             <el-select v-model="consumeForm.product_id" filterable placeholder="选择店内副食" @change="selectProduct">
                <el-option v-for="p in products" :key="p.id" :label="p.name" :value="p.id" />
             </el-select>
          </el-form-item>
          <el-form-item label="显示名称">
             <el-input v-model="consumeForm.name" />
          </el-form-item>
          <el-form-item label="单价">
             <el-input-number v-model="consumeForm.price" :precision="2" />
          </el-form-item>
          <el-form-item label="数量">
             <el-input-number v-model="consumeForm.quantity" :min="1" />
          </el-form-item>
       </el-form>
       <template #footer>
          <el-button type="primary" @click="submitConsume">确 认</el-button>
       </template>
    </el-dialog>

    <!-- 结算汇总弹窗 -->

    <el-dialog v-model="showSettleDialog" title="场次结算账单" width="500px">
       <div v-if="settleSummary" class="settle-content">
          <div class="summary-line">
             <span>开始时间:</span>
             <span>{{ new Date(settleSummary.start_time).toLocaleString() }}</span>
          </div>
          <div class="summary-line">
             <span>桌台基础费:</span>
             <span class="price">￥{{ (settleSummary.rental_fee ?? 0).toFixed(2) }}</span>
          </div>
          
          <el-divider content-position="left">消费明细</el-divider>
          <div v-for="c in settleSummary.consumptions" :key="c.id" class="detail-item">
             <span>{{ c.name }} x {{ c.quantity }}</span>
             <span>￥{{ (c.subtotal ?? 0).toFixed(2) }}</span>
          </div>
          <div v-if="settleSummary.consumptions.length === 0" style="text-align: center; color: #999">
             暂无加码消费
          </div>
          
          <el-divider />
          <div class="summary-line total">
             <span>应付合计:</span>
             <span class="price total-price">￥{{ (settleSummary.total_amount ?? 0).toFixed(2) }}</span>
          </div>

          <div class="payment-methods">
             <el-button v-if="(settleSummary.total_amount ?? 0) === 0" type="success" size="large" @click="directRelease">直接退台（无需支付）</el-button>
             <el-button v-else type="primary" size="large" @click="goToPayment">去结算 (支付方式选择)</el-button>
          </div>
       </div>
    </el-dialog>

    <!-- 支付弹窗 -->
    <PaymentDialog 
      v-model="showPayment" 
      :order="currentOrder" 
      @success="onPaymentSuccess" 
    />
  </div>
</template>


<style scoped>
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.header-actions h2 {
  margin: 0;
}
.table-grid {
  padding-bottom: 50px;
}

.settle-content {
  padding: 10px;
}
.summary-line {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
  font-size: 16px;
}
.summary-line.total {
  font-size: 20px;
  font-weight: bold;
}
.total-price {
  color: #f56c6c;
}
.detail-item {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}
.payment-methods {
  display: flex;
  justify-content: space-around;
  margin-top: 30px;
}
</style>

