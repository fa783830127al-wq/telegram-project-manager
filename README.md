# Telegram Project Management System

نظام إدارة مشاريع متكامل عبر Telegram مع تكامل Google Drive، مصمم ليكون منتجاً حقيقياً (Production-grade).

## المميزات
- واجهة Telegram Bot سهلة الاستخدام.
- تكامل كامل مع Google Drive لرفع الملفات.
- نظام إدارة مهام ومشاريع.
- قاعدة بيانات SQLite (قابلة للترقية لـ PostgreSQL).
- جاهز للنشر على Render.com باستخدام Webhooks.

## هيكل المشروع
- `backend/bot/`: معالجات الرسائل ولوحات المفاتيح.
- `backend/services/`: خدمات Google Drive والمصادقة وإدارة المشاريع.
- `backend/database/`: نماذج البيانات والتعامل مع قاعدة البيانات.
- `config/`: ملفات الإعدادات (بما في ذلك مفاتيح Google).

## تعليمات النشر على Render.com
1. ارفع الكود إلى مستودع GitHub الخاص بك.
2. أنشئ "Web Service" جديدة على Render.
3. اربط المستودع.
4. أضف المتغيرات البيئية التالية:
   - `TELEGRAM_BOT_TOKEN`: التوكن الخاص بك.
   - `RENDER_EXTERNAL_URL`: رابط الخدمة الذي يوفره Render (مثلاً `https://your-app.onrender.com`).
   - `ADMIN_ID`: معرف التلجرام الخاص بك.
5. سيقوم النظام تلقائياً بضبط الـ Webhook وبدء العمل.

## ملاحظات أمنية
- تم تضمين ملف `google_credentials.json` بناءً على طلبك، ولكن في العادة يجب إضافته كمتغير بيئي أو ملف سري مشفر.
