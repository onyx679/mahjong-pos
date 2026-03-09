<script setup>
import { computed } from 'vue'

const props = defineProps({
  table: Object
})

const emit = defineEmits(['open', 'detail', 'settle'])

const statusType = computed(() => {
  if (props.table.status === 'idle') return 'info'
  return 'success'
})

const statusLabel = computed(() => {
  if (props.table.status === 'idle') return '空闲'
  return '使用中'
})

const typeLabel = computed(() => {
  return props.table.type === 'billing' ? '计费桌' : '记账桌'
})
</script>

<template>
  <el-card class="table-card" :class="{ 'is-active': table.status !== 'idle' }" shadow="hover">
    <div class="card-body">
      <div class="header">
        <span class="name">{{ table.name }}</span>
        <el-tag :type="statusType" size="small">{{ statusLabel }}</el-tag>
      </div>
      
      <div class="info">
        <div class="item">类型: {{ typeLabel }}</div>
        <div class="item" v-if="table.type === 'billing'">价格: ￥{{ table.rental_price }}/场</div>
        
        <div v-if="table.current_session" class="session-info">
           <div class="time">开始: {{ new Date(table.current_session.start_time).toLocaleTimeString() }}</div>
           <div class="total">消费: ￥{{ table.current_session.total_consumption.toFixed(2) }}</div>
        </div>
      </div>

      <div class="actions">
        <el-button v-if="table.status === 'idle'" type="primary" size="small" @click="emit('open', table)">开启</el-button>
        <template v-else>
           <el-button type="success" size="small" @click="emit('detail', table)">加消费</el-button>
           <el-button type="warning" size="small" @click="emit('settle', table)">结账</el-button>
        </template>
      </div>
    </div>
  </el-card>
</template>

<style scoped>
.table-card {
  margin-bottom: 20px;
  position: relative;
}
.is-active {
  border-left: 5px solid #67c23a;
}
.card-body {
  height: 160px;
  display: flex;
  flex-direction: column;
}
.header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
}
.name {
  font-weight: bold;
}
.info {
  flex: 1;
  font-size: 13px;
  color: #606266;
}
.session-info {
  margin-top: 10px;
  padding-top: 5px;
  border-top: 1px dashed #dcdfe6;
  color: #409EFF;
}
.actions {
  display: flex;
  justify-content: space-around;
  margin-top: 10px;
}
</style>
