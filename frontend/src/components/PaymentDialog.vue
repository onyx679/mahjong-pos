<script setup>
import { ref, computed, watch } from 'vue'
import api from '@/api'
import { useScanner } from '@/composables/useScanner'
import { ElMessage } from 'element-plus'

const props = defineProps({
  modelValue: Boolean,
  order: Object
})

const emit = defineEmits(['update:modelValue', 'success'])

const loading = ref(false)
const manualAmount = ref(0)
const paidAmount = ref(0) // 已经支付成功的部分 (针对混合支付)

const remainingAmount = computed(() => {
  if (!props.order) return 0
  return Math.max(0, props.order.pay_amount - paidAmount.value)
})

// 监听扫码枪
const { buffer } = useScanner(async (code) => {
  if (!props.modelValue) return
  if (remainingAmount.value <= 0) return
  
  loading.value = true
  try {
    const res = await api.post('/payments/pay', {
      order_id: props.order.id,
      amount: remainingAmount.value,
      auth_code: code
    })

    paidAmount.value = Number(res.paid_amount ?? paidAmount.value)
    
    if (res.is_completed) {
      ElMessage.success('支付全额完成')
      emit('success')
      close()
    } else {
      const remaining = Number(res.remaining_amount ?? remainingAmount.value)
      ElMessage.info(`部分支付成功，还剩: ￥${remaining.toFixed(2)}`)
    }
  } catch (e) {}
  loading.value = false
})

const handleManualPay = async (method) => {
  const amount = method === 'member_balance' ? remainingAmount.value : (manualAmount.value || remainingAmount.value)
  if (amount <= 0) return ElMessage.warning('支付金额必须大于 0')
  
  loading.value = true
  try {
    const res = await api.post('/payments/pay', {
      order_id: props.order.id,
      amount: amount,
      payment_method: method
    })

    paidAmount.value = Number(res.paid_amount ?? paidAmount.value)
    
    if (res.is_completed) {
       ElMessage.success('结算成功')
       emit('success')
       close()
    } else {
       manualAmount.value = 0
       const remaining = Number(res.remaining_amount ?? remainingAmount.value)
       ElMessage.info(`部分支付成功，还剩: ￥${remaining.toFixed(2)}`)
    }
  } catch (e) {}
  loading.value = false
}

const close = () => {
  emit('update:modelValue', false)
  paidAmount.value = 0
  manualAmount.value = 0
}

watch(() => props.modelValue, (val) => {
  if (val) {
    paidAmount.value = 0
    manualAmount.value = 0
  }
})
</script>

<template>
  <el-dialog 
    title="统一收银台" 
    :model-value="modelValue" 
    @update:model-value="close"
    width="500px" 
    destroy-on-close
    :close-on-click-modal="false"
  >
    <div v-if="order" v-loading="loading" class="payment-box">
       <div class="order-info">
          <div class="no">订单号: {{ order.order_no }}</div>
          <div class="amount-row">
             <span>应付总计:</span>
             <span class="price total">￥{{ order.pay_amount.toFixed(2) }}</span>
          </div>
          <div v-if="paidAmount > 0" class="amount-row paid">
             <span>已付金额:</span>
             <span class="price">￥{{ paidAmount.toFixed(2) }}</span>
          </div>
          <div class="amount-row remaining">
             <span>待付金额:</span>
             <span class="price big">￥{{ remainingAmount.toFixed(2) }}</span>
          </div>
       </div>

       <div class="scan-tip">
          <el-icon size="40"><Iphone /></el-icon>
          <p>请使用扫码枪扫描客户【微信/支付宝】付款码</p>
          <div class="buffer-val" v-if="buffer">正在输入: {{ buffer }}</div>
       </div>

       <el-divider>其它支付方式</el-divider>
       
       <div class="manual-input">
          <el-input-number v-model="manualAmount" :precision="2" placeholder="输入金额" style="width: 150px" />
          <el-button type="info" @click="handleManualPay('cash')">现金记账</el-button>
          <el-button v-if="order.member_id" type="warning" @click="handleManualPay('member_balance')">余额抵扣</el-button>
       </div>
    </div>
  </el-dialog>
</template>

<style scoped>
.payment-box {
  text-align: center;
}
.order-info {
  background: #fdf6ec;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}
.order-info .no {
  font-size: 12px;
  color: #909399;
  margin-bottom: 10px;
}
.amount-row {
  display: flex;
  justify-content: space-between;
  margin: 5px 20px;
  font-size: 16px;
}
.price {
  font-weight: bold;
}
.big {
  font-size: 24px;
  color: #f56c6c;
}
.remaining {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #e6a23c;
}

.scan-tip {
  margin: 30px 0;
  color: #606266;
}
.scan-tip p {
  margin-top: 10px;
  font-size: 14px;
}
.buffer-val {
  font-family: monospace;
  color: #409EFF;
  font-size: 12px;
}

.manual-input {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 10px;
}
</style>
