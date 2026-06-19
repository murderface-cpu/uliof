<script setup>
import { onMounted, ref } from 'vue'
import api from '@/services/api'
import AppCard from '@/components/base/AppCard.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import { useUiStore } from '@/stores/ui'
import { ROLES } from '@/utils/constants'

const ui = useUiStore()
const users = ref([])
const loading = ref(true)

const load = async () => {
  loading.value = true
  try {
    const res = await api.get('/users/', { params: { page_size: 50, ordering: '-created_at' } })
    users.value = res.data?.data || []
  } catch (err) { ui.error('Failed to load users.') }
  finally { loading.value = false }
}
onMounted(load)

const changeRole = async (u, role) => {
  try {
    await api.patch(`/users/${u.id}/role/`, { role })
    ui.success('Role updated.')
    await load()
  } catch (err) { ui.error('Failed to update role.') }
}

const toggleActive = async (u) => {
  try {
    if (u.is_active) await api.post(`/users/${u.id}/deactivate/`)
    else await api.post(`/users/${u.id}/reactivate/`)
    await load()
  } catch (err) { ui.error('Failed.') }
}
</script>

<template>
  <div class="container-page py-8">
    <h1 class="section-heading mb-4">User Management</h1>
    <AppCard padding="none">
      <div v-if="loading" class="p-6 text-center text-basalt-500">Loading…</div>
      <table v-else class="w-full text-sm">
        <thead class="bg-ivory-200/50 text-xs uppercase tracking-wider text-basalt-500">
          <tr>
            <th class="text-left px-4 py-2">Name / Email</th>
            <th class="text-left px-4 py-2">Role</th>
            <th class="text-left px-4 py-2">Zone</th>
            <th class="text-left px-4 py-2">MFA</th>
            <th class="text-left px-4 py-2">Active</th>
            <th class="px-4 py-2"></th>
          </tr>
        </thead>
        <tbody class="divide-y divide-basalt-50">
          <tr v-for="u in users" :key="u.id">
            <td class="px-4 py-3">
              <div class="font-medium">{{ u.full_name || u.email }}</div>
              <div class="text-xs text-basalt-500">{{ u.email }}</div>
            </td>
            <td class="px-4 py-3">
              <AppSelect
                :model-value="u.role"
                :options="ROLES"
                @update:modelValue="(r) => changeRole(u, r)"
              />
            </td>
            <td class="px-4 py-3 text-basalt-500">{{ u.settlement_zone || '-' }}</td>
            <td class="px-4 py-3">
              <span v-if="u.mfa_enabled" class="badge badge-teal">Enabled</span>
              <span v-else class="badge badge-basalt">Off</span>
            </td>
            <td class="px-4 py-3">
              <span :class="u.is_active ? 'text-teal-600' : 'text-red-600'">{{ u.is_active ? 'Yes' : 'No' }}</span>
            </td>
            <td class="px-4 py-3 text-right">
              <button class="text-xs text-clay-400 hover:underline" @click="toggleActive(u)">
                {{ u.is_active ? 'Deactivate' : 'Reactivate' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </AppCard>
  </div>
</template>
