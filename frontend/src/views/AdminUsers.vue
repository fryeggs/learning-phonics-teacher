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

    <el-alert v-if="error" :title="error" type="error" show-icon :closable="false" />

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
        <TemporaryPasswordForm
          v-if="resettingRequestId === request.id"
          class="request-reset-form"
          :loading="isSaving(request.user_id)"
          @submit="resolveResetRequest(request, $event)"
          @cancel="cancelRequestReset"
        />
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
            :disabled="isSelf(account) || isSaving(account.id)"
            active-text="启用"
            inactive-text="停用账号"
            @change="setActive(account, Boolean($event))"
          />
        </div>
        <div>
          <el-switch
            :model-value="account.is_admin"
            :disabled="isSelf(account) || isSaving(account.id)"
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
            :disabled="isSelf(account) || isSaving(account.id)"
            @click="deleteAccount(account)"
          >
            永久删除
          </el-button>
        </div>

        <TemporaryPasswordForm
          v-if="resettingUser?.id === account.id"
          class="password-reset"
          :loading="isSaving(account.id)"
          @submit="resetPassword(account, $event)"
          @cancel="cancelPasswordReset"
        />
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
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import TemporaryPasswordForm from '@/components/TemporaryPasswordForm.vue'
import { adminAPI, type AdminPasswordResetRequest } from '@/services/api'
import { useAuthStore, type User } from '@/stores/auth'
import { apiErrorMessage } from '@/utils/apiError'
import { createGenerationGuard } from '@/utils/generationGuard'

const authStore = useAuthStore()
const accounts = ref<User[]>([])
const query = ref('')
const page = ref(1)
const pageSize = 20
const total = ref(0)
const loading = ref(false)
const savingIds = ref<ReadonlySet<number>>(new Set<number>())
const error = ref('')
const resettingUser = ref<User | null>(null)
const resetRequests = ref<AdminPasswordResetRequest[]>([])
const resettingRequestId = ref<number | null>(null)
const accountListGeneration = createGenerationGuard()
const resetListGeneration = createGenerationGuard()

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const isSelf = (account: User) => account.id === authStore.user?.id
const isSaving = (accountId: number) => savingIds.value.has(accountId)

const startSaving = (accountId: number) => {
  if (isSaving(accountId)) return false
  savingIds.value = new Set([...savingIds.value, accountId])
  return true
}

const finishSaving = (accountId: number) => {
  const remaining = new Set(savingIds.value)
  remaining.delete(accountId)
  savingIds.value = remaining
}

const withAccountSaving = async (
  accountId: number,
  fallback: string,
  action: () => Promise<void>,
) => {
  if (!startSaving(accountId)) return
  try {
    await action()
  } catch (err: unknown) {
    ElMessage.error(apiErrorMessage(err, fallback))
  } finally {
    finishSaving(accountId)
  }
}

const loadUsers = async () => {
  const request = accountListGeneration.advance()
  loading.value = true
  error.value = ''
  try {
    const response = await adminAPI.listUsers({ q: query.value.trim(), page: page.value, page_size: pageSize })
    if (!accountListGeneration.isCurrent(request)) return
    accounts.value = response.data.items
    total.value = response.data.total
  } catch (err: unknown) {
    if (accountListGeneration.isCurrent(request)) {
      error.value = apiErrorMessage(err, '账号列表加载失败，请检查后端服务。')
    }
  } finally {
    if (accountListGeneration.isCurrent(request)) loading.value = false
  }
}

const loadResetRequests = async () => {
  const request = resetListGeneration.advance()
  try {
    const response = await adminAPI.listPasswordResetRequests()
    if (resetListGeneration.isCurrent(request)) resetRequests.value = response.data
  } catch (err: unknown) {
    if (resetListGeneration.isCurrent(request)) {
      error.value = apiErrorMessage(err, '密码找回申请加载失败。')
    }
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
  await withAccountSaving(account.id, '账号状态修改失败', async () => {
    const response = await adminAPI.setActive(account.id, isActive)
    replaceAccount(response.data)
    ElMessage.success(isActive ? '账号已启用' : '账号已停用')
  })
}

const setAdmin = async (account: User, isAdmin: boolean) => {
  await withAccountSaving(account.id, '管理员权限修改失败', async () => {
    const response = await adminAPI.setAdmin(account.id, isAdmin)
    replaceAccount(response.data)
    ElMessage.success(isAdmin ? '已授予管理员权限' : '已撤销管理员权限')
  })
}

const openPasswordReset = (account: User) => {
  resettingUser.value = account
}

const cancelPasswordReset = () => {
  resettingUser.value = null
}

const resetPassword = async (account: User, password: string) => {
  await withAccountSaving(account.id, '密码重置失败', async () => {
    await adminAPI.resetPassword(account.id, password)
    ElMessage.success('密码已重置，请安全告知该账号本人')
    cancelPasswordReset()
    await loadResetRequests()
  })
}

const openRequestReset = (requestId: number) => {
  resettingRequestId.value = requestId
}

const cancelRequestReset = () => {
  resettingRequestId.value = null
}

const resolveResetRequest = async (request: AdminPasswordResetRequest, password: string) => {
  await withAccountSaving(request.user_id, '密码重置失败', async () => {
    await adminAPI.resetPassword(request.user_id, password)
    cancelRequestReset()
    await loadResetRequests()
    ElMessage.success('密码已重置，旧登录状态已全部撤销')
  })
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

  await withAccountSaving(account.id, '账号删除失败', async () => {
    await adminAPI.deleteUser(account.id)
    if (resettingUser.value?.id === account.id) cancelPasswordReset()
    if (accounts.value.length === 1 && page.value > 1) page.value -= 1
    await loadUsers()
    await loadResetRequests()
    ElMessage.success('账号及其学习记录已永久删除')
  })
}

onMounted(() => Promise.all([loadUsers(), loadResetRequests()]))
onUnmounted(() => {
  accountListGeneration.advance()
  resetListGeneration.advance()
})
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
.request-reset-form { grid-column: 1 / -1; }
.account-table { margin-top: 16px; border: 1px solid #d9e2ec; background: #fff; }
.table-row { display: grid; grid-template-columns: 1.1fr 1.5fr .8fr 1fr .7fr; gap: 16px; align-items: center; padding: 14px 16px; border-bottom: 1px solid #e5e7eb; }
.table-row:last-child { border-bottom: 0; }
.table-head { background: #f1f5f9; color: #475569; font-size: 13px; font-weight: 700; }
.identity, .contact { min-width: 0; display: grid; gap: 4px; }
.identity span, .contact small { color: #64748b; overflow-wrap: anywhere; }
.contact > span { overflow-wrap: anywhere; }
.actions { display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; }
.password-reset { grid-column: 1 / -1; padding-top: 12px; border-top: 1px dashed #cbd5e1; }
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
  .search-bar { grid-template-columns: 1fr; }
  .section-heading, .recovery-row { grid-template-columns: 1fr; flex-direction: column; }
  .table-row { grid-template-columns: 1fr; }
  .identity, .contact, .password-reset { grid-column: auto; }
}
</style>
