<template>
  <section class="admin-page">
    <header class="page-header">
      <div>
        <p class="eyebrow">管理员</p>
        <h1>账号管理</h1>
      </div>
      <div class="summary" aria-live="polite">共 {{ total }} 个账号</div>
    </header>

    <form class="search-bar" @submit.prevent="searchUsers">
      <el-input v-model="query" placeholder="搜索账号、邮箱或姓名" clearable />
      <el-button type="primary" native-type="submit" :loading="loading">搜索账号</el-button>
    </form>

    <div v-if="error" class="load-error">
      <el-alert :title="error" type="error" show-icon :closable="false" />
      <el-button :loading="loading" @click="loadPage">重新加载</el-button>
    </div>

    <section v-if="resetRequests.length" class="recovery-requests">
      <div class="section-heading">
        <div>
          <h2>忘记密码申请</h2>
          <p>邮件未送达时，可为普通账号设置临时密码，并通过可信渠道告知本人。</p>
        </div>
        <span>{{ resetRequests.length }} 条待处理</span>
      </div>
      <article v-for="request in resetRequests" :key="request.id" class="recovery-row">
        <div>
          <strong>{{ request.full_name || request.username }} · @{{ request.username }}</strong>
          <small>{{ request.email }} · {{ recoveryStatus(request.status) }} · {{ formatTime(request.requested_at) }}</small>
        </div>
        <el-button
          v-if="request.user_id !== authStore.user?.id"
          @click="openRequestReset(request.id)"
        >设置临时密码</el-button>
        <span v-else class="self-note">当前管理员请在“设置”中修改密码</span>
        <form
          v-if="resettingRequestId === request.id"
          class="request-reset-form"
          @submit.prevent="resolveResetRequest(request)"
        >
          <el-input
            v-model="requestTemporaryPassword"
            type="password"
            show-password
            minlength="12"
            placeholder="输入至少 12 位临时密码"
          />
          <el-button type="primary" native-type="submit" :loading="savingId === request.user_id">确认重置</el-button>
          <el-button @click="cancelRequestReset">取消</el-button>
        </form>
      </article>
    </section>

    <div class="account-table" :aria-busy="loading">
      <div class="table-row table-head" aria-hidden="true">
        <span>账号</span><span>联系方式</span><span>状态</span><span>管理员权限</span><span>操作</span>
      </div>

      <article v-for="account in accounts" :key="account.id" class="table-row">
        <div class="identity">
          <strong>{{ account.full_name || account.username }}</strong>
          <span>@{{ account.username }}</span>
        </div>
        <div class="contact">
          <span>{{ account.email }}</span>
          <small>学习 {{ account.study_days }} 天 · 已学 {{ account.total_learned }}</small>
        </div>
        <div>
          <el-switch
            :model-value="account.is_active"
            :disabled="isSelf(account) || savingId === account.id"
            active-text="启用"
            inactive-text="停用账号"
            @change="setActive(account, Boolean($event))"
          />
        </div>
        <div>
          <el-switch
            :model-value="account.is_admin"
            :disabled="isSelf(account) || savingId === account.id"
            active-text="管理员"
            inactive-text="普通账号"
            @change="setAdmin(account, Boolean($event))"
          />
        </div>
        <div class="actions">
          <el-button :disabled="isSelf(account)" @click="openPasswordReset(account)">重置密码</el-button>
          <el-button
            type="danger"
            plain
            :disabled="isSelf(account) || savingId === account.id"
            @click="deleteAccount(account)"
          >
            永久删除
          </el-button>
        </div>

        <form
          v-if="resettingUser?.id === account.id"
          class="password-reset"
          @submit.prevent="resetPassword(account)"
        >
          <el-input
            v-model="temporaryPassword"
            type="password"
            show-password
            minlength="12"
            placeholder="输入至少 12 位临时密码"
          />
          <el-button type="primary" native-type="submit" :loading="savingId === account.id">确认重置</el-button>
          <el-button @click="cancelPasswordReset">取消</el-button>
        </form>
      </article>

      <p v-if="!loading && accounts.length === 0" class="empty">没有找到符合条件的账号。</p>
    </div>

    <footer class="pagination">
      <el-button :disabled="page <= 1 || loading" @click="changePage(page - 1)">上一页</el-button>
      <span>第 {{ page }} / {{ totalPages }} 页</span>
      <el-button :disabled="page >= totalPages || loading" @click="changePage(page + 1)">下一页</el-button>
    </footer>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminAPI, getApiErrorMessage, type AdminPasswordResetRequest } from '@/services/api'
import { useAuthStore, type User } from '@/stores/auth'

const authStore = useAuthStore()
const accounts = ref<User[]>([])
const query = ref('')
const page = ref(1)
const pageSize = 20
const total = ref(0)
const loading = ref(false)
const savingId = ref<number | null>(null)
const error = ref('')
const resettingUser = ref<User | null>(null)
const temporaryPassword = ref('')
const resetRequests = ref<AdminPasswordResetRequest[]>([])
const resettingRequestId = ref<number | null>(null)
const requestTemporaryPassword = ref('')

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const isSelf = (account: User) => account.id === authStore.user?.id

const loadUsers = async () => {
  loading.value = true
  error.value = ''
  try {
    const response = await adminAPI.listUsers({ q: query.value.trim(), page: page.value, page_size: pageSize })
    accounts.value = response.data.items
    total.value = response.data.total
  } catch (err: any) {
    error.value = getApiErrorMessage(err, '账号列表加载失败。')
  } finally {
    loading.value = false
  }
}

const loadResetRequests = async () => {
  try {
    const response = await adminAPI.listPasswordResetRequests()
    resetRequests.value = response.data
  } catch (err: any) {
    error.value = getApiErrorMessage(err, '密码找回申请加载失败。')
  }
}

const searchUsers = () => {
  page.value = 1
  loadUsers()
}

const changePage = (nextPage: number) => {
  page.value = nextPage
  loadUsers()
}

const replaceAccount = (updated: User) => {
  accounts.value = accounts.value.map((account) => account.id === updated.id ? updated : account)
}

const setActive = async (account: User, isActive: boolean) => {
  savingId.value = account.id
  try {
    const response = await adminAPI.setActive(account.id, isActive)
    replaceAccount(response.data)
    ElMessage.success(isActive ? '账号已启用' : '账号已停用')
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '账号状态修改失败')
  } finally {
    savingId.value = null
  }
}

const setAdmin = async (account: User, isAdmin: boolean) => {
  savingId.value = account.id
  try {
    const response = await adminAPI.setAdmin(account.id, isAdmin)
    replaceAccount(response.data)
    ElMessage.success(isAdmin ? '已授予管理员权限' : '已撤销管理员权限')
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '管理员权限修改失败')
  } finally {
    savingId.value = null
  }
}

const openPasswordReset = (account: User) => {
  resettingUser.value = account
  temporaryPassword.value = ''
}

const cancelPasswordReset = () => {
  resettingUser.value = null
  temporaryPassword.value = ''
}

const resetPassword = async (account: User) => {
  if (temporaryPassword.value.length < 12) {
    ElMessage.warning('临时密码至少需要 12 位')
    return
  }
  savingId.value = account.id
  try {
    await adminAPI.resetPassword(account.id, temporaryPassword.value)
    ElMessage.success('密码已重置，请安全告知该账号本人')
    cancelPasswordReset()
    await loadResetRequests()
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '密码重置失败')
  } finally {
    savingId.value = null
  }
}

const openRequestReset = (requestId: number) => {
  resettingRequestId.value = requestId
  requestTemporaryPassword.value = ''
}

const cancelRequestReset = () => {
  resettingRequestId.value = null
  requestTemporaryPassword.value = ''
}

const resolveResetRequest = async (request: AdminPasswordResetRequest) => {
  if (requestTemporaryPassword.value.length < 12) {
    ElMessage.warning('临时密码至少需要 12 位')
    return
  }
  savingId.value = request.user_id
  try {
    await adminAPI.resetPassword(request.user_id, requestTemporaryPassword.value)
    cancelRequestReset()
    await loadResetRequests()
    ElMessage.success('密码已重置，旧登录状态已全部撤销')
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '密码重置失败')
  } finally {
    savingId.value = null
  }
}

const recoveryStatus = (status: AdminPasswordResetRequest['status']) => ({
  pending: '等待管理员处理',
  sent: '重置邮件已发送',
  expired: '邮件链接已过期',
}[status])

const formatTime = (value: string) => new Date(value).toLocaleString('zh-CN')

const deleteAccount = async (account: User) => {
  try {
    await ElMessageBox.prompt(
      `此操作会永久删除 @${account.username} 及其全部学习记录。请输入用户名确认。`,
      '永久删除账号',
      {
        confirmButtonText: '永久删除',
        cancelButtonText: '取消',
        type: 'warning',
        inputPlaceholder: '请输入用户名',
        inputValidator: (value) => value === account.username || '用户名不匹配'
      }
    )
  } catch (err) {
    if (err === 'cancel' || err === 'close') return
    ElMessage.error('删除确认失败')
    return
  }

  savingId.value = account.id
  try {
    await adminAPI.deleteUser(account.id)
    if (resettingUser.value?.id === account.id) cancelPasswordReset()
    if (accounts.value.length === 1 && page.value > 1) page.value -= 1
    await loadUsers()
    await loadResetRequests()
    ElMessage.success('账号及其学习记录已永久删除')
  } catch (err: any) {
    ElMessage.error(err.response?.data?.detail || '账号删除失败')
  } finally {
    savingId.value = null
  }
}

const loadPage = async () => {
  error.value = ''
  await Promise.all([loadUsers(), loadResetRequests()])
}

onMounted(loadPage)
</script>

<style scoped>
.admin-page { max-width: 1280px; margin: 0 auto; }
.page-header { display: flex; align-items: end; justify-content: space-between; gap: 20px; margin-bottom: 22px; }
.eyebrow { color: #0369a1; font-weight: 700; }
h1 { margin-top: 4px; font-size: 30px; color: #172554; }
.summary { color: #475569; }
.search-bar { display: grid; grid-template-columns: minmax(240px, 520px) auto; gap: 10px; margin-bottom: 18px; }
.recovery-requests { margin: 18px 0; padding: 18px; border: 1px solid #bfdbfe; border-radius: 8px; background: #eff6ff; }
.section-heading { display: flex; justify-content: space-between; gap: 20px; margin-bottom: 12px; }
.section-heading h2, .section-heading p { margin: 0; }
.section-heading p { margin-top: 4px; color: #475569; }
.recovery-row { display: grid; grid-template-columns: 1fr auto; gap: 12px; align-items: center; padding: 12px 0; border-top: 1px solid #bfdbfe; }
.recovery-row > div { display: grid; gap: 4px; }
.recovery-row small, .self-note { color: #64748b; }
.request-reset-form { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(220px, 420px) auto auto; gap: 8px; }
.account-table { margin-top: 16px; border: 1px solid #d9e2ec; background: #fff; }
.table-row { display: grid; grid-template-columns: 1.1fr 1.5fr .8fr 1fr .7fr; gap: 16px; align-items: center; padding: 14px 16px; border-bottom: 1px solid #e5e7eb; }
.table-row:last-child { border-bottom: 0; }
.table-head { background: #f1f5f9; color: #475569; font-size: 13px; font-weight: 700; }
.identity, .contact { min-width: 0; display: grid; gap: 4px; }
.identity span, .contact small { color: #64748b; overflow-wrap: anywhere; }
.contact > span { overflow-wrap: anywhere; }
.actions { display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; }
.password-reset { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(220px, 420px) auto auto; gap: 8px; padding-top: 12px; border-top: 1px dashed #cbd5e1; }
.empty { padding: 28px; text-align: center; color: #64748b; }
.pagination { display: flex; justify-content: flex-end; align-items: center; gap: 14px; margin-top: 16px; color: #475569; }
@media (max-width: 900px) {
  .table-head { display: none; }
  .table-row { grid-template-columns: 1fr 1fr; }
  .identity, .contact, .password-reset { grid-column: 1 / -1; }
  .actions { justify-content: flex-start; }
}
@media (max-width: 560px) {
  .page-header { align-items: start; flex-direction: column; }
  .search-bar, .password-reset, .request-reset-form { grid-template-columns: 1fr; }
  .section-heading, .recovery-row { grid-template-columns: 1fr; flex-direction: column; }
  .table-row { grid-template-columns: 1fr; }
  .identity, .contact, .password-reset { grid-column: auto; }
}
</style>
