#!/bin/bash
# Script fix lỗi KeyError: 'hr_luong_co_ban' trên Odoo
# Chạy: bash fix_hr_luong_co_ban.sh

set -e

echo "============================================================"
echo "  FIX: KeyError 'hr_luong_co_ban' trong ir.actions.act_window"
echo "============================================================"

# 1. Dừng Odoo nếu đang chạy
echo ""
echo "[1/5] Đang dừng Odoo..."
pkill -f "odoo-bin" 2>/dev/null || true
sleep 2
echo "  OK - Odoo đã dừng"

# 2. Hỏi tên DB (mặc định odoo2005)
echo ""
echo "[2/5] Nhập tên database (mặc định: odoo2005):"
read -r DB_NAME
DB_NAME=${DB_NAME:-odoo2005}
echo "  Database: $DB_NAME"

# 3. Kiểm tra action 202 trong DB
echo ""
echo "[3/5] Truy vấn action 202 trong DB..."
PGPASSWORD=Duc@12345 psql -h localhost -p 5431 -U odoo -d "$DB_NAME" <<EOF
-- Xem action 202
\echo '-- Action 202 --'
SELECT id, name, res_model, search_view_id
FROM ir_actions_act_window WHERE id=202;

-- Xem các action trỏ tới hr_luong_co_ban
\echo
\echo '-- Tất cả action trỏ tới hr_luong_co_ban --'
SELECT id, name, res_model, search_view_id
FROM ir_actions_act_window WHERE res_model='hr_luong_co_ban' ORDER BY id;

-- Xem các action trỏ tới qlkh.task (vì đã tách module)
\echo
\echo '-- Tất cả action trỏ tới qlkh.task --'
SELECT id, name, res_model, search_view_id
FROM ir_actions_act_window WHERE res_model='qlkh.task' ORDER BY id;
EOF

# 4. Hỏi xác nhận trước khi sửa
echo ""
echo "[4/5] Có muốn set search_view_id=NULL cho action 202? (y/n)"
read -r CONFIRM
if [[ "$CONFIRM" == "y" || "$CONFIRM" == "Y" ]]; then
    PGPASSWORD=Duc@12345 psql -h localhost -p 5431 -U odoo -d "$DB_NAME" -c \
        "UPDATE ir_actions_act_window SET search_view_id=NULL WHERE id=202;"
    PGPASSWORD=Duc@12345 psql -h localhost -p 5431 -U odoo -d "$DB_NAME" -c \
        "UPDATE ir_actions_act_window SET search_view_id=NULL WHERE res_model='hr_luong_co_ban';"
    echo "  OK - Đã xóa search_view_id"
else
    echo "  Bỏ qua bước UPDATE"
fi

# 5. Upgrade DB
echo ""
echo "[5/5] Upgrade database $DB_NAME ..."
cd ~/Business-Internship || cd /home/admin2005/Business-Internship

if [ -d venv ]; then
    source venv/bin/activate
fi

python3 odoo-bin -c odoo.conf -d "$DB_NAME" \
    -u nhan_su,quan_ly_cham_cong_luong,quan_ly_van_ban,quan_ly_khach_hang,quan_ly_cong_viec \
    --stop-after-init

echo ""
echo "============================================================"
echo "  HOÀN THÀNH. Bây giờ bạn có thể khởi động Odoo:"
echo "  python3 odoo-bin -c odoo.conf"
echo "============================================================"