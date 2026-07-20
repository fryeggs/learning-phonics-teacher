<template>
  <form class="temporary-password-form" @submit.prevent="submit">
    <el-input
      v-model="password"
      type="password"
      show-password
      minlength="12"
      placeholder="输入至少 12 位临时密码"
    />
    <el-button type="primary" native-type="submit" :loading="loading">确认重置</el-button>
    <el-button @click="cancel">取消</el-button>
  </form>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

withDefaults(defineProps<{
  loading?: boolean
}>(), {
  loading: false,
})

const emit = defineEmits<{
  submit: [password: string]
  cancel: []
}>()

const password = ref('')

const submit = () => {
  if (password.value.length < 12) {
    ElMessage.warning('临时密码至少需要 12 位')
    return
  }
  emit('submit', password.value)
}

const cancel = () => {
  password.value = ''
  emit('cancel')
}
</script>

<style scoped>
.temporary-password-form {
  display: grid;
  grid-template-columns: minmax(220px, 420px) auto auto;
  gap: 8px;
}

@media (max-width: 560px) {
  .temporary-password-form { grid-template-columns: 1fr; }
}
</style>
