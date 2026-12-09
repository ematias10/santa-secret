// Contratos de tipos TypeScript para el frontend de Amigo Secreto

export interface UserGiftProfile {
  public_id: string
  email: string | null
  name: string
  first_name?: string
  last_name?: string
  phone?: string | null
  is_managed_member?: boolean
  avatar_seed: string
  shirt_size: string
  pants_size: string
  shoe_size: string
  favorite_colors: string
  interests_and_hobbies: string
  dislikes_and_allergies: string
  wishlist_notes: string
  is_profile_complete: boolean
}

export interface GroupMemberAdminInfo {
  phone: string | null
  is_managed_member: boolean
  whatsapp_sent_at: string | null
}

export interface GroupMemberSummary {
  public_id: string
  name: string
  last_name?: string
  avatar_seed: string
  is_profile_complete: boolean
  role: 'ADMIN' | 'MEMBER'
  status: 'PENDING' | 'APPROVED'
  joined_at: string
  admin_info?: GroupMemberAdminInfo | null
}

export interface WhatsAppMessageItem {
  public_id: string
  name: string
  phone: string | null
  is_managed_member: boolean
  is_profile_complete: boolean
  whatsapp_sent_at: string | null
  pin: string | null
  message: string | null
  whatsapp_url: string | null
}

export interface FamilyAssignmentItem {
  group_id: string
  group_name: string
  event_date: string
  budget_min: number
  budget_max: number
  exchange_type: 'SECRET_SANTA' | 'ALL_TO_ALL'
  status: 'OPEN' | 'DRAWN' | 'CLOSED'
  is_admin: boolean
  receiver: UserGiftProfile | null
}

export interface ExclusionRuleItem {
  giver_public_id: string
  giver_name: string
  excluded_receiver_public_id: string
  excluded_receiver_name: string
}

export interface ExchangeGroupItem {
  id: string
  name: string
  description: string
  exchange_type: 'SECRET_SANTA' | 'ALL_TO_ALL'
  status: 'OPEN' | 'DRAWN' | 'CLOSED'
  event_date: string
  budget_min: number
  budget_max: number
  invite_token: string
  requires_approval: boolean
  created_by_name: string
  member_count: number
  my_role: 'ADMIN' | 'MEMBER' | null
  my_membership_status: 'PENDING' | 'APPROVED' | null
  created_at: string
  members?: GroupMemberSummary[]
  exclusions?: ExclusionRuleItem[]
}

export interface PublicInvitePreview {
  group_name: string
  description: string
  created_by_name: string
  event_date: string
  member_count: number
  budget_min: number
  budget_max: number
  exchange_type: 'SECRET_SANTA' | 'ALL_TO_ALL'
  status: 'OPEN' | 'DRAWN' | 'CLOSED'
  requires_approval: boolean
  invite_token: string
}

export interface SecretSantaMatchResult {
  group_id: string
  group_name: string
  is_revealed_by_giver: boolean
  revealed_at: string | null
  receiver: UserGiftProfile
}

