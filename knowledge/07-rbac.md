# Role RBAC của Azure Virtual Desktop
<!-- refs: rbac rbacbuiltin customrole pim -->

## 1. Bảng role built-in

![Mỗi role gắn với một loại đối tượng. Người dùng cuối chỉ cần Desktop Virtualization User trên app group.](diagrams/rbac-scope.svg)

| Role | Làm được | Không làm được |
|---|---|---|
| **Desktop Virtualization Contributor** | Mọi thứ trên AVD (pool, app group, workspace, session host) | Gán role cho người khác, tạo VM |
| **Desktop Virtualization Reader** | Xem mọi tài nguyên AVD | Sửa |
| **Host Pool Contributor** | Quản lý host pool, kể cả **RDP Properties**, tạo token | Tạo VM (cần thêm *Virtual Machine Contributor*) (Q331, Q324) |
| **Session Host Operator** | Xem, xóa session host, bật drain mode | Thêm host qua portal (vì không có quyền ghi host pool). Ngoài portal thì thêm được khi có token hợp lệ (Q74) |
| **Application Group Contributor** | Quản lý app group và app | **Gán user** (cần *User Access Administrator*) (Q58, Q337) |
| **Application Group Reader** | Xem app group và app bên trong | |
| **Workspace Contributor** | Quản lý workspace, gắn app group | (Q335) |
| **User Session Operator** | Gửi tin nhắn, ngắt kết nối, đăng xuất phiên | Kết nối vào desktop (Q51) |
| **Desktop Virtualization User** (trên **app group**) | **Kết nối/dùng** desktop hoặc app | Đây là quyền người dùng cuối (Q73, Q129) |
| **Power On Contributor** | Bật VM (Start VM on Connect) | Gán cho service principal AVD |
| **Power On Off Contributor** | Bật và tắt VM (scaling plan) | Gán cho service principal AVD |
| **Virtual Machine User Login / Administrator Login** | Đăng nhập VM **Entra-joined** | Quản lý AVD |

## 2. Mẹo chọn role (least privilege)

1. Xác định **đối tượng**: host pool, app group, workspace hay session.
2. Xác định **mức độ**: chỉ xem (Reader), quản lý (Contributor) hay vận hành (Operator).
3. Cần **gán quyền cho người khác** thì thêm **User Access Administrator**.
4. Cần **tạo VM** thì thêm **Virtual Machine Contributor**.

## 3. Role ngoài AVD hay gặp

- Quản lý bảo mật toàn tenant trong Defender for Cloud: Entra role **Security Administrator**. Người gán role này: **Privileged Role Administrator** (Q77).
- Owner/Contributor trên storage account là role **control plane**, **không** cho phép truy cập dữ liệu SMB. Phải dùng role *Storage File Data SMB Share…* (Q49).
