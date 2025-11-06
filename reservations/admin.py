from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Store, Reservation


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """カスタムユーザー管理"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'region', 'phone_number', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'gender', 'region')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone_number')
    
    fieldsets = UserAdmin.fieldsets + (
        ('追加情報', {
            'fields': ('birth_date', 'gender', 'region', 'phone_number')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('追加情報', {
            'fields': ('birth_date', 'gender', 'region', 'phone_number')
        }),
    )


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    """店舗管理"""
    list_display = ('name', 'region', 'table_count', 'seat_capacity', 'is_active', 'created_at')
    list_filter = ('region', 'is_active', 'created_at')
    search_fields = ('name', 'region', 'address')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('基本情報', {
            'fields': ('name', 'region', 'address')
        }),
        ('店舗設備', {
            'fields': ('table_count', 'seat_capacity', 'budget_min', 'budget_max')
        }),
        ('営業時間', {
            'fields': ('open_time', 'close_time')
        }),
        ('予約設定', {
            'fields': ('reservation_interval', 'advance_booking_days')
        }),
        ('連絡先', {
            'fields': ('phone_number', 'email')
        }),
        ('システム', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    """予約管理"""
    list_display = ('store', 'user', 'reservation_datetime', 'party_size', 'status', 'created_at')
    list_filter = ('status', 'store', 'reservation_datetime', 'created_at')
    search_fields = ('store__name', 'user__username', 'contact_name', 'contact_phone')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'reservation_datetime'
    
    fieldsets = (
        ('予約基本情報', {
            'fields': ('store', 'user', 'status')
        }),
        ('予約詳細', {
            'fields': ('reservation_datetime', 'party_size', 'duration_minutes')
        }),
        ('連絡先情報', {
            'fields': ('contact_name', 'contact_phone', 'contact_email')
        }),
        ('特記事項', {
            'fields': ('special_requests',)
        }),
        ('システム情報', {
            'fields': ('created_at', 'updated_at', 'cancelled_at')
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """キャンセル済みの予約は編集不可にする"""
        readonly = list(self.readonly_fields)
        if obj and obj.status == 'cancelled':
            readonly.extend(['store', 'user', 'reservation_datetime', 'party_size'])
        return readonly
