<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const products = ref([])
const categories = ref([])
const keyword = ref('')

const fetchCategories = async () => {
  categories.value = await api.get('/products/categories')
}

const fetchProducts = async () => {
  loading.value = true
  products.value = await api.get('/products/', { params: { keyword: keyword.value } })
  loading.value = false
}

// 分类管理
const showCatDialog = ref(false)
const catForm = ref({ name: '', sort_order: 0 })
const handleAddCat = () => {
  catForm.value = { name: '', sort_order: 0 }
  showCatDialog.value = true
}
const submitCat = async () => {
  await api.post('/products/categories', catForm.value)
  ElMessage.success('分类添加成功')
  showCatDialog.value = false
  fetchCategories()
}

// 商品管理
const showProdDialog = ref(false)
const isEdit = ref(false)
const prodForm = ref({
  name: '', barcode: '', category_id: null, 
  sale_price: 0, purchase_price: 0, stock: 0, unit: '个'
})

const handleAddProd = () => {
  isEdit.value = false
  prodForm.value = { name: '', barcode: '', category_id: null, sale_price: 0, purchase_price: 0, stock: 0, unit: '个' }
  showProdDialog.value = true
}

const handleEditProd = (row) => {
  isEdit.value = true
  prodForm.value = { ...row }
  showProdDialog.value = true
}

const submitProd = async () => {
  if (isEdit.value) {
    await api.put(`/products/${prodForm.value.id}`, prodForm.value)
    ElMessage.success('更新成功')
  } else {
    await api.post('/products/', prodForm.value)
    ElMessage.success('添加成功')
  }
  showProdDialog.value = false
  fetchProducts()
}

const deleteProd = (row) => {
  ElMessageBox.confirm('确定删除该商品吗?', '提示').then(async () => {
     await api.delete(`/products/${row.id}`)
     ElMessage.success('已删除')
     fetchProducts()
  })
}

onMounted(() => {
  fetchCategories()
  fetchProducts()
})
</script>

<template>
  <div class="products-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <div class="left">
            <el-input 
              v-model="keyword" 
              placeholder="搜索商品名/拼音/条码" 
              clearable 
              style="width: 250px" 
              @keyup.enter="fetchProducts"
            />
            <el-button type="primary" icon="Search" @click="fetchProducts" style="margin-left: 10px">查询</el-button>
          </div>
          <div class="right">
            <el-button type="success" icon="Plus" @click="handleAddCat">分类管理</el-button>
            <el-button type="primary" icon="Plus" @click="handleAddProd">新增商品</el-button>
          </div>
        </div>
      </template>

      <el-table :data="products" v-loading="loading" border style="width: 100%">
        <el-table-column prop="barcode" label="条码" width="150" />
        <el-table-column prop="name" label="商品名称" min-width="150" />
        <el-table-column label="分类" width="120">
          <template #default="{ row }">
             {{ row.category?.name || '未分类' }}
          </template>
        </el-table-column>
        <el-table-column prop="sale_price" label="售价" width="100">
           <template #default="{ row }">￥{{ row.sale_price.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="100" />
        <el-table-column prop="unit" label="单位" width="80" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleEditProd(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteProd(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 商品弹窗 -->
    <el-dialog v-model="showProdDialog" :title="isEdit ? '编辑商品' : '新增商品'" width="500px">
      <el-form :model="prodForm" label-width="80px">
        <el-form-item label="条形码">
          <el-input v-model="prodForm.barcode" />
        </el-form-item>
        <el-form-item label="商品名称">
          <el-input v-model="prodForm.name" />
        </el-form-item>
        <el-form-item label="所属分类">
          <el-select v-model="prodForm.category_id" placeholder="请选择分类">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="售价">
          <el-input-number v-model="prodForm.sale_price" :precision="2" :step="0.5" />
        </el-form-item>
        <el-form-item label="进价">
          <el-input-number v-model="prodForm.purchase_price" :precision="2" :step="0.5" />
        </el-form-item>
        <el-form-item label="库存">
          <el-input-number v-model="prodForm.stock" :min="0" />
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="prodForm.unit" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showProdDialog = false">取消</el-button>
        <el-button type="primary" @click="submitProd">确定</el-button>
      </template>
    </el-dialog>

    <!-- 分类弹窗(简化) -->
    <el-dialog v-model="showCatDialog" title="管理分类" width="400px">
      <el-form :model="catForm" label-width="80px">
        <el-form-item label="分类名">
          <el-input v-model="catForm.name" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="catForm.sort_order" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="primary" @click="submitCat">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
