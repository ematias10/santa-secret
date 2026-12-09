// Store global de grupos de intercambio, invitaciones y sorteos de Amigo Secreto
import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApi } from '~/composables/useApi'
import type {
  ExchangeGroupItem,
  ExclusionRuleItem,
  FamilyAssignmentItem,
  PublicInvitePreview,
  SecretSantaMatchResult,
  UserGiftProfile,
  WhatsAppMessageItem
} from '~/types'

export const useGroupStore = defineStore('groups', () => {
  const { apiFetch } = useApi()

  const groups = ref<ExchangeGroupItem[]>([])
  const activeGroup = ref<ExchangeGroupItem | null>(null)
  const myMatch = ref<SecretSantaMatchResult | null>(null)
  const isLoading = ref(false)

  async function fetchMyGroups(): Promise<ExchangeGroupItem[]> {
    isLoading.value = true
    try {
      const data = await apiFetch<ExchangeGroupItem[]>('/groups/')
      groups.value = data
      return data
    } finally {
      isLoading.value = false
    }
  }

  async function fetchGroupDetail(groupId: string): Promise<ExchangeGroupItem> {
    isLoading.value = true
    try {
      const data = await apiFetch<ExchangeGroupItem>(`/groups/${groupId}/`)
      activeGroup.value = data
      return data
    } finally {
      isLoading.value = false
    }
  }

  async function createGroup(payload: {
    name: string
    description: string
    exchange_type: 'SECRET_SANTA' | 'ALL_TO_ALL'
    event_date: string
    budget_min: number
    budget_max: number
    requires_approval: boolean
  }): Promise<ExchangeGroupItem> {
    const created = await apiFetch<ExchangeGroupItem>('/groups/', {
      method: 'POST',
      body: payload
    })
    groups.value = [created, ...groups.value]
    activeGroup.value = created
    return created
  }

  async function fetchInvitePreview(inviteToken: string): Promise<PublicInvitePreview> {
    return await apiFetch<PublicInvitePreview>(`/invites/${encodeURIComponent(inviteToken)}/`)
  }

  async function joinGroupByInvite(inviteToken: string) {
    return await apiFetch<{
      message: string
      group_id: string
      membership_status: 'PENDING' | 'APPROVED'
      role: 'ADMIN' | 'MEMBER'
    }>(`/invites/${encodeURIComponent(inviteToken)}/join/`, {
      method: 'POST'
    })
  }

  async function executeDraw(groupId: string) {
    const result = await apiFetch<{
      message: string
      status: 'DRAWN'
      total_matches: number
    }>(`/groups/${groupId}/draw/`, {
      method: 'POST'
    })
    await fetchGroupDetail(groupId)
    return result
  }

  async function fetchMyMatch(groupId: string): Promise<SecretSantaMatchResult> {
    const data = await apiFetch<SecretSantaMatchResult>(`/groups/${groupId}/my-match/`)
    myMatch.value = data
    return data
  }

  async function revealMyMatch(groupId: string): Promise<SecretSantaMatchResult> {
    const data = await apiFetch<SecretSantaMatchResult>(`/groups/${groupId}/my-match/`, {
      method: 'POST'
    })
    myMatch.value = data
    return data
  }

  async function fetchMemberGiftProfile(
    groupId: string,
    userPublicId: string
  ): Promise<UserGiftProfile> {
    return await apiFetch<UserGiftProfile>(
      `/groups/${groupId}/members/${userPublicId}/profile/`
    )
  }

  async function addExclusionRule(
    groupId: string,
    payload: {
      giver_public_id: string
      excluded_receiver_public_id: string
      bidirectional?: boolean
    }
  ): Promise<ExclusionRuleItem[]> {
    const created = await apiFetch<ExclusionRuleItem[]>(`/groups/${groupId}/exclusions/`, {
      method: 'POST',
      body: payload
    })
    await fetchGroupDetail(groupId)
    return created
  }

  async function approvePendingMember(groupId: string, userPublicId: string) {
    await apiFetch(`/groups/${groupId}/members/${userPublicId}/approve/`, {
      method: 'POST'
    })
    await fetchGroupDetail(groupId)
  }

  async function bulkAddMembers(
    groupId: string,
    members: Array<{ first_name: string; last_name: string; phone: string }>
  ) {
    const res = await apiFetch<{ message: string; members: any[] }>(
      `/groups/${groupId}/members/bulk/`,
      {
        method: 'POST',
        body: { members }
      }
    )
    await fetchGroupDetail(groupId)
    return res
  }

  async function updateManagedMember(
    groupId: string,
    userPublicId: string,
    data: { first_name?: string; last_name?: string; phone?: string }
  ) {
    const res = await apiFetch(`/groups/${groupId}/members/${userPublicId}/`, {
      method: 'PATCH',
      body: data
    })
    await fetchGroupDetail(groupId)
    return res
  }

  async function removeGroupMember(groupId: string, userPublicId: string) {
    await apiFetch(`/groups/${groupId}/members/${userPublicId}/`, {
      method: 'DELETE'
    })
    await fetchGroupDetail(groupId)
  }

  async function fetchWhatsAppMessages(
    groupId: string
  ): Promise<{ group_name: string; members: WhatsAppMessageItem[] }> {
    return await apiFetch<{ group_name: string; members: WhatsAppMessageItem[] }>(
      `/groups/${groupId}/whatsapp-messages/`
    )
  }

  async function regenerateWhatsAppMessage(
    groupId: string,
    userPublicId: string
  ): Promise<WhatsAppMessageItem> {
    return await apiFetch<WhatsAppMessageItem>(
      `/groups/${groupId}/whatsapp-messages/${userPublicId}/`,
      { method: 'POST' }
    )
  }

  async function markWhatsAppSent(
    groupId: string,
    userPublicId: string,
    sent = true
  ): Promise<{ whatsapp_sent_at: string | null }> {
    return await apiFetch<{ whatsapp_sent_at: string | null }>(
      `/groups/${groupId}/whatsapp-messages/${userPublicId}/sent/`,
      { method: sent ? 'POST' : 'DELETE' }
    )
  }

  async function fetchMyAssignments(): Promise<FamilyAssignmentItem[]> {
    return await apiFetch<FamilyAssignmentItem[]>('/users/me/assignments/')
  }

  return {
    groups,
    activeGroup,
    myMatch,
    isLoading,
    fetchMyGroups,
    fetchGroupDetail,
    createGroup,
    fetchInvitePreview,
    joinGroupByInvite,
    executeDraw,
    fetchMyMatch,
    revealMyMatch,
    fetchMemberGiftProfile,
    addExclusionRule,
    approvePendingMember,
    bulkAddMembers,
    updateManagedMember,
    removeGroupMember,
    fetchWhatsAppMessages,
    regenerateWhatsAppMessage,
    markWhatsAppSent,
    fetchMyAssignments
  }
})

