# Database Schema & Django Models Specification

## 1. Modelo de Usuario (`users/models.py`)
Extiende `AbstractUser`. El login principal será por `email`.

- `public_id`: `UUIDField(default=uuid.uuid4, unique=True, db_index=True)`
- `email`: `EmailField(unique=True)`
- `avatar_seed`: `CharField(max_length=50)` (Semilla para generar avatares estilo DiceBear/8-bit sin requerir subida de archivos S3 en el MVP).
- **Datos de Perfil de Regalo (Opcionales en el registro, editables después):**
  - `shirt_size`: `CharField(max_length=10, blank=True)` (Ej: S, M, L, XL)
  - `pants_size`: `CharField(max_length=10, blank=True)` (Ej: 40, 42, M)
  - `shoe_size`: `CharField(max_length=10, blank=True)` (Ej: 41 EUR / 26 cm)
  - `favorite_colors`: `CharField(max_length=150, blank=True)`
  - `interests_and_hobbies`: `TextField(blank=True)`
  - `dislikes_and_allergies`: `TextField(blank=True)` (Lo que NO quiere recibir o restricciones)
  - `wishlist_notes`: `TextField(blank=True)` (Ideas concretas o links de referencia)
  - `is_profile_complete`: `BooleanField(default=False)` (Se calcula automáticamente al guardar si tiene al menos 3 campos de regalo llenos).

## 2. Modelos de Intercambio (`groups/models.py`)

### `ExchangeGroup`
- `id`: `UUIDField(primary_key=True, default=uuid.uuid4, editable=False)`
- `name`: `CharField(max_length=100)`
- `description`: `TextField(blank=True)`
- `exchange_type`: `CharField(choices=[('SECRET_SANTA', 'Amigo Secreto'), ('ALL_TO_ALL', 'Regalos para Todos')])`
- `status`: `CharField(choices=[('OPEN', 'Abierto a registro'), ('DRAWN', 'Sorteo realizado'), ('CLOSED', 'Finalizado')], default='OPEN')`
- `event_date`: `DateField()`
- `budget_min`: `PositiveIntegerField(default=0)` (En CLP u otra moneda entera)
- `budget_max`: `PositiveIntegerField()`
- `invite_token`: `UUIDField(default=uuid.uuid4, unique=True, db_index=True)` (Se puede regenerar si se filtra el link)
- `requires_approval`: `BooleanField(default=False)`
- `created_by`: `ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')`
- `created_at`: `DateTimeField(auto_now_add=True)`

### `GroupMembership`
- `group`: `ForeignKey(ExchangeGroup, on_delete=models.CASCADE, related_name='memberships')`
- `user`: `ForeignKey(User, on_delete=models.CASCADE, related_name='group_memberships')`
- `role`: `CharField(choices=[('ADMIN', 'Administrador'), ('MEMBER', 'Participante')], default='MEMBER')`
- `status`: `CharField(choices=[('PENDING', 'Pendiente'), ('APPROVED', 'Aprobado')], default='APPROVED')`
- `joined_at`: `DateTimeField(auto_now_add=True)`
- **Meta:** `UniqueConstraint(fields=['group', 'user'], name='unique_user_per_group')`

### `ExclusionRule` (Restricciones de Sorteo - Ej: Parejas que no quieren regalarse entre sí)
- `group`: `ForeignKey(ExchangeGroup, on_delete=models.CASCADE, related_name='exclusions')`
- `giver`: `ForeignKey(User, on_delete=models.CASCADE, related_name='excluded_from_giving')`
- `excluded_receiver`: `ForeignKey(User, on_delete=models.CASCADE, related_name='excluded_from_receiving')`
- **Meta:** `UniqueConstraint(fields=['group', 'giver', 'excluded_receiver'], name='unique_exclusion_rule')`

### `SecretSantaMatch`
- `group`: `ForeignKey(ExchangeGroup, on_delete=models.CASCADE, related_name='matches')`
- `giver`: `ForeignKey(User, on_delete=models.CASCADE, related_name='giving_matches')`
- `receiver`: `ForeignKey(User, on_delete=models.CASCADE, related_name='receiving_matches')`
- `is_revealed_by_giver`: `BooleanField(default=False)` (Para animar la primera vez que abre su tarjeta)
- `revealed_at`: `DateTimeField(null=True, blank=True)`
- **Meta:**
  - `UniqueConstraint(fields=['group', 'giver'], name='one_receiver_per_giver_in_group')`
  - `UniqueConstraint(fields=['group', 'receiver'], name='one_giver_per_receiver_in_group')`
  - `CheckConstraint(check=~Q(giver=F('receiver')), name='prevent_self_match')`