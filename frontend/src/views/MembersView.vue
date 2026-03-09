<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'

const members = ref([])
const loading = ref(false)
const keyword = ref('')

const fetchMembers = async () => {
  loading.value = true
  members.value = await api.get('/members/', { params: { keyword: keyword.value } })
  loading.value = false
}

const showDialog = ref(false)
const form = ref({ phone: '', name: '', discount: 100 })
const handleAdd = () => {
  form.value = { phone: '', name: '', discount: 100 }
  showDialog.value = true
}

const submit = async () => {
  await api.post('/members/', form.value)
  ElMessage.success('特邀会员入驻')
  showDialog.value = false
  fetchMembers()
}

// 充值处理
const showRechargeDialog = ref(false)
const rechargeForm = ref({ id: null, name: '', amount: 100, payment_method: 'cash' })
const handleRecharge = (row) => {
  rechargeForm.value = { id: row.id, name: row.name, phone: row.phone, amount: 100, payment_method: 'cash' }
  showRechargeDialog.value = true
}
const submitRecharge = async () => {
  await api.post(`/members/${rechargeForm.value.id}/recharge`, {
     amount: rechargeForm.value.amount,
     payment_method: rechargeForm.value.payment_method
  })
  ElMessage.success('充值成功')
  showRechargeDialog.value = false
  fetchMembers()
}

// 历史流水
const showHistoryDialog = ref(false)
const history = ref([])
const handleHistory = async (row) => {
  history.value = await api.get(`/members/${row.id}/transactions`)
  showHistoryDialog.value = true
}

onMounted(fetchMembers)

</script>

<template>
  <div>
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between">
           <div>
             <el-input v-model="keyword" placeholder="搜手机号/姓名" clearable style="width: 200px" @keyup.enter="fetchMembers" />
             <el-button type="primary" style="margin-left: 10px" @click="fetchMembers">搜索</el-button>
           </div>
           <el-button type="primary" @click="handleAdd">新增会员</el-button>
        </div>
      </template>

      <el-table :data="members" v-loading="loading">
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="balance" label="余额" width="100">
           <template #default="{ row }">￥{{ row.balance.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="discount" label="折扣 (%)" width="100" />
        <el-table-column prop="total_recharge" label="累计充值" width="120" />
        <el-table-column label="操作">
           <template #default="{ row }">
              <el-button size="small" type="success" @click="handleRecharge(row)">充值</el-button>
              <el-button size="small" @click="handleHistory(row)">资金流水</el-button>
           </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 流水记录弹窗 -->
    <el-dialog v-model="showHistoryDialog" title="资金变动明细" width="700px">
       <el-table :data="history" size="small">
          <el-table-column prop="created_at" label="时间" width="160">
             <template #default="{ row }">{{ new Date(row.created_at).toLocaleString() }}</template>
          </el-table-column>
          <el-table-column prop="type" label="类型" width="80">
             <template #default="{ row }">
                <el-tag :type="row.type === 'recharge' ? 'success' : 'danger'">{{ row.type === 'recharge' ? '充值' : '消费' }}</el-tag>
             </template>
          </el-table-column>
          <el-table-column prop="amount" label="金额" width="100">
             <template #default="{ row }">
                {{ row.type === 'recharge' ? '+' : '-' }}￥{{ Math.abs(row.amount).toFixed(2) }}
             </template>
          </el-table-column>
          <el-table-column prop="balance_after" label="变动后" width="100" />
          <el-table-column prop="remark" label="备注" />
       </el-table>
    </el-dialog>


    <el-dialog v-model="showDialog" title="办卡" width="400px">
       <el-form :model="form" label-width="80px">
          <el-form-item label="手机号">
             <el-input v-model="form.phone" />
          </el-form-item>
          <el-form-item label="姓名">
             <el-input v-model="form.name" />
          </el-form-item>
          <el-form-item label="折扣值">
             <el-input-number v-model="form.discount" :min="1" :max="100" />
             <div style="font-size: 12px; color: #999">100表示原价，90表示9折</div>
          </el-form-item>
       </el-form>
       <template #footer>
          <el-button @click="showDialog = false">取消</el-button>
          <el-button type="primary" @click="submit">确定</el-button>
       </template>
    </el-dialog>

    <el-dialog v-model="showRechargeDialog" title="余额大笔充值" width="400px">
       <div style="margin-bottom: 20px">
          会员：{{ rechargeForm.name }} ({{ rechargeForm.phone }})
       </div>
       <el-form :model="rechargeForm" label-width="80px">
          <el-form-item label="充值金额">
             <el-input-number v-model="rechargeForm.amount" :min="1" :precision="2" />
          </el-form-item>
          <el-form-item label="支付方式">
             <el-select v-model="rechargeForm.payment_method">
                <el-option label="现金" value="cash" />
                <el-option label="微信" value="wechat" />
                <el-option label="支付宝" value="alipay" />
             </el-select>
          </el-form-item>
       </el-form>
       <template #footer>
          <el-button type="primary" @click="submitRecharge">立即充值</el-button>
       </template>
    </el-dialog>
  </div>
</template>
