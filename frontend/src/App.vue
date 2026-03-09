<script setup>
import { RouterView, useRoute, useRouter } from 'vue-router'
import { computed } from 'vue'

const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => {
  return route.path
})
</script>

<template>
  <el-container class="layout-container">
    <el-aside width="200px" class="aside">
      <div class="logo">
        <h2>麻将馆收银系统</h2>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="el-menu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        router
      >
        <el-menu-item index="/cashier">
          <el-icon><ShoppingTrolley /></el-icon>
          <span>收银台 (副食)</span>
        </el-menu-item>
        <el-menu-item index="/tables">
          <el-icon><Grid /></el-icon>
          <span>桌台管理 (麻将)</span>
        </el-menu-item>
        <el-menu-item index="/members">
          <el-icon><User /></el-icon>
          <span>会员系统</span>
        </el-menu-item>
        <el-menu-item index="/products">
          <el-icon><Goods /></el-icon>
          <span>商品库存</span>
        </el-menu-item>
        <el-menu-item index="/stats">
          <el-icon><DataLine /></el-icon>
          <span>营业统计</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-main class="main-content">
      <RouterView />
    </el-main>
  </el-container>
</template>

<style scoped>
.layout-container {
  height: 100vh;
  width: 100vw;
  margin: 0;
  padding: 0;
}
.aside {
  background-color: #304156;
  height: 100vh;
}
.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: white;
  border-bottom: 1px solid #1f2d3d;
}
.logo h2 {
  margin: 0;
  font-size: 18px;
}
.el-menu {
  border-right: none;
}
.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  height: 100vh;
  overflow-y: auto;
}
</style>
<style>
body {
  margin: 0;
  padding: 0;
  font-family: "Helvetica Neue", Helvetica, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
}
</style>
