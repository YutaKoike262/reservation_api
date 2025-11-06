# DB設計レビュー結果

## 提供されたDB設計の分析

### 🔍 **現在の設計の問題点**

#### 1. **予約テーブルの不完全性**
- 予約ステータス（確定/キャンセル/待機）が不足
- 予約作成日時・更新日時が不足
- 予約終了時間が不足（開始時間のみでは不十分）
- 連絡先情報（電話番号、メールアドレス）が不足

#### 2. **店テーブルの不足項目**
- 営業時間情報が不足
- 連絡先情報が不足
- 予約受付可能時間帯が不足
- 店舗の詳細情報（住所、説明）が不足

#### 3. **ユーザーテーブルの不足項目**
- 連絡先情報（電話番号、メールアドレス）が不足
- ユーザー名が不足
- アカウント管理情報が不足

## 💡 **改善提案**

### Django Models での実装案

```python
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class User(AbstractUser):
    """ユーザーテーブル"""
    birth_date = models.DateField(null=True, blank=True, verbose_name="生年月日")
    gender = models.CharField(
        max_length=10, 
        choices=[('male', '男性'), ('female', '女性'), ('other', 'その他')],
        null=True, blank=True, verbose_name="性別"
    )
    region = models.CharField(max_length=100, null=True, blank=True, verbose_name="居住地域")
    phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name="電話番号")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

class Store(models.Model):
    """店舗テーブル"""
    name = models.CharField(max_length=200, verbose_name="店名")
    region = models.CharField(max_length=100, verbose_name="地域")
    address = models.TextField(verbose_name="住所")
    table_count = models.PositiveIntegerField(verbose_name="テーブル数")
    seat_capacity = models.PositiveIntegerField(verbose_name="総座席数")
    budget_min = models.PositiveIntegerField(verbose_name="予算下限")
    budget_max = models.PositiveIntegerField(verbose_name="予算上限")
    
    # 営業時間
    open_time = models.TimeField(verbose_name="開店時間")
    close_time = models.TimeField(verbose_name="閉店時間")
    
    # 予約設定
    reservation_interval = models.PositiveIntegerField(
        default=30, verbose_name="予約間隔（分）"
    )
    advance_booking_days = models.PositiveIntegerField(
        default=30, verbose_name="事前予約可能日数"
    )
    
    # 連絡先
    phone_number = models.CharField(max_length=20, verbose_name="電話番号")
    email = models.EmailField(null=True, blank=True, verbose_name="メールアドレス")
    
    # システム項目
    is_active = models.BooleanField(default=True, verbose_name="営業中")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

class Reservation(models.Model):
    """予約テーブル"""
    STATUS_CHOICES = [
        ('pending', '予約確認中'),
        ('confirmed', '予約確定'),
        ('cancelled', 'キャンセル'),
        ('completed', '来店完了'),
        ('no_show', '無断キャンセル'),
    ]
    
    store = models.ForeignKey(Store, on_delete=models.CASCADE, verbose_name="店舗")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ユーザー")
    
    # 予約詳細
    party_size = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name="予約人数"
    )
    reservation_datetime = models.DateTimeField(verbose_name="予約日時")
    duration_minutes = models.PositiveIntegerField(
        default=120, verbose_name="利用予定時間（分）"
    )
    
    # ステータス管理
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, 
        default='pending', verbose_name="予約ステータス"
    )
    
    # 連絡先（予約時点での情報保持）
    contact_name = models.CharField(max_length=100, verbose_name="連絡先名")
    contact_phone = models.CharField(max_length=20, verbose_name="連絡先電話番号")
    contact_email = models.EmailField(null=True, blank=True, verbose_name="連絡先メール")
    
    # 特記事項
    special_requests = models.TextField(null=True, blank=True, verbose_name="特別要望")
    
    # システム項目
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="予約作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")
    cancelled_at = models.DateTimeField(null=True, blank=True, verbose_name="キャンセル日時")
    
    class Meta:
        # 同一店舗・同一時間での重複予約防止用インデックス
        indexes = [
            models.Index(fields=['store', 'reservation_datetime']),
            models.Index(fields=['user', 'reservation_datetime']),
            models.Index(fields=['status', 'reservation_datetime']),
        ]
        
        # 制約
        constraints = [
            models.CheckConstraint(
                check=models.Q(party_size__gte=1),
                name='positive_party_size'
            ),
        ]
```

## 🎯 **主要な改善点**

1. **予約管理の強化**
   - ステータス管理（確認中→確定→完了）
   - 予約時間の開始・終了管理
   - キャンセル日時の記録

2. **営業時間・予約制御**
   - 店舗の営業時間設定
   - 予約間隔の設定
   - 事前予約可能期間の制限

3. **連絡先情報の充実**
   - 各エンティティに適切な連絡先情報
   - 予約時点での連絡先情報保持

4. **データ整合性の確保**
   - 適切な外部キー制約
   - チェック制約による値の妥当性確保
   - インデックスによるパフォーマンス最適化

5. **拡張性の考慮**
   - 特別要望フィールド
   - ステータス管理による柔軟な予約フロー
   - 将来的な機能追加に対応可能な設計

## 推奨される次のステップ

1. Django プロジェクトの初期化
2. 提案されたモデルの実装
3. マイグレーションファイルの作成
4. REST API エンドポイントの設計・実装
5. 予約ロジックの実装（重複チェック等）
