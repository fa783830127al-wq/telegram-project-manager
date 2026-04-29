# Telegram Project Management System 🚀

نظام متكامل لإدارة المشاريع عبر تيليغرام مع تكامل Google Drive، مصمم ليكون منتجاً حقيقياً (Production-ready).

## الميزات الرئيسية
- **واجهة تيليغرام:** إدارة كاملة عبر الأزرار التفاعلية.
- **تكامل Google Drive:** رفع الملفات تلقائياً وتنظيمها في مجلدات.
- **إدارة المهام:** تتبع المهام لكل مشروع.
- **نظام الأدوار:** (Admin / Manager / Employee).
- **جاهز للنشر:** إعدادات كاملة لمنصة Render.com.

## هيكلية المشروع
```text
backend/
├── bot/         # معالجات رسائل تيليغرام
├── services/    # خدمات (Drive, Auth, Project)
├── database/    # نماذج قاعدة البيانات (SQLAlchemy)
└── main.py      # نقطة الانطلاق (FastAPI + Webhook)
```

## تعليمات النشر على Render.com
1. قم برفع الكود على مستودع GitHub خاص بك.
2. اربط المستودع بمنصة Render.
3. أضف المتغيرات البيئية التالية:
   - `TELEGRAM_BOT_TOKEN`: التوكن الخاص بالبوت.
   - `ADMIN_ID`: معرف التيليغرام الخاص بك.
   - `GOOGLE_CREDENTIALS_JSON`: محتوى ملف JSON الخاص بحساب الخدمة (Service Account).
4. المنصة ستستخدم ملف `render.yaml` لضبط الإعدادات تلقائياً.

## ملاحظات أمنية
- لا تشارك ملف `.env` أو مفاتيح Google Drive علناً.
- النظام يستخدم `SQLite` مع `Persistent Disk` على Render لضمان بقاء البيانات.
