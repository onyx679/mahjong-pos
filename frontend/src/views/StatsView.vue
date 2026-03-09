<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const stats = ref({ today_revenue: 0, total_revenue: 0, today_orders: 0, total_orders: 0 })
const orders = ref([])
const loading = ref(false)

const fetchData = async () => {
  loading.value = true
  try {
    stats.value = await api.get('/stats/dashboard')
    orders.value = await api.get('/stats/orders')
  } catch (e) {}
  loading.value = false
}

const getMethodLabel = (m) => {
   const MAP = { 
     'wechat': '微信', 'alipay': '支付宝', 
     'cash': '现金', 'member_balance': '余额' 
   }
   return MAP[m] || m
}

onMounted(fetchData)
</script>

<template>
  <div class="stats-container">
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="label">今日营业额</div>
          <div class="value">￥{{ (stats.today_revenue ?? 0).toFixed(2) }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="label">成交订单 (今日)</div>
          <div class="value">{{ stats.today_orders }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card primary">
          <div class="label">累计总营收</div>
          <div class="value">￥{{ (stats.total_revenue ?? 0).toFixed(2) }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="label">累计成交订单</div>
          <div class="value">{{ stats.total_orders }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="order-history">
      <template #header>
        <div class="header">
           <span>最近 100 笔订单记录</span>
           <el-button icon="Refresh" @click="fetchData">刷新</el-button>
        </div>
      </template>

      <el-table :data="orders" v-loading="loading" stripe border>
        <el-table-column prop="order_no" label="订单号" width="180" />
        <el-table-column prop="created_at" label="时间" width="160">
           <template #default="{ row }">{{ new Date(row.created_at).toLocaleString() }}</template>
        </el-table-column>
        <el-table-column prop="type" label="类型" width="100">
           <template #default="{ row }">
             <el-tag :type="row.type === 'retail' ? 'primary' : 'warning'">
                {{ row.type === 'retail' ? '副食零售' : '桌台结算' }}
             </el-tag>
           </template>
        </el-table-column>
        <el-table-column prop="pay_amount" label="支付金额" width="120">
           <template #default="{ row }">￥{{ (row.pay_amount ?? 0).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="payment_method" label="支付方式" width="100">
           <template #default="{ row }">{{ getMethodLabel(row.payment_method) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
           <template #default="{ row }">
              <el-tag type="success" effect="dark" v-if="row.status === 'paid'">已支付</el-tag>
              <el-tag type="info" v-else>待支付</el-tag>
           </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" />
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.stat-cards {
  margin-bottom: 20px;
}
.stat-card {
  text-align: center;
}
.stat-card .label {
  color: #909399;
  font-size: 14px;
  margin-bottom: 10px;
}
.stat-card .value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}
.stat-card.primary .value {
  color: #409EFF;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
