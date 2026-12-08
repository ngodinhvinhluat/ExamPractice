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

<!-- quiz -->
? Helpdesk cần đăng xuất phiên người dùng. Role ít quyền nhất?
+ User Session Operator
- Session Host Operator
- Desktop Virtualization Contributor
= User Session Operator gửi tin nhắn, ngắt kết nối và đăng xuất phiên (Q51).
? Desktop Virtualization User phải gán ở đâu để người dùng mở được desktop?
+ Application group
- Host pool
- Workspace
= Người dùng được gán vào app group (Q73).
<!-- /quiz -->

## 2. Mẹo chọn role (least privilege)

1. Xác định **đối tượng**: host pool, app group, workspace hay session.
2. Xác định **mức độ**: chỉ xem (Reader), quản lý (Contributor) hay vận hành (Operator).
3. Cần **gán quyền cho người khác** thì thêm **User Access Administrator**.
4. Cần **tạo VM** thì thêm **Virtual Machine Contributor**.

**Thử tay:** chọn role ít quyền nhất cho từng tình huống.

<!-- widget: rbac -->

<!-- quiz -->
? Application Group Contributor có gán người dùng vào app group được không?
- Được
+ Không, cần thêm User Access Administrator
- Được, nếu là app group Desktop
= Gán quyền cho người khác cần User Access Administrator (Q58, Q337).
<!-- /quiz -->

## 3. Role ngoài AVD hay gặp

- Quản lý bảo mật toàn tenant trong Defender for Cloud: Entra role **Security Administrator**. Người gán role này: **Privileged Role Administrator** (Q77).
- Owner/Contributor trên storage account là role **control plane**, **không** cho phép truy cập dữ liệu SMB. Phải dùng role *Storage File Data SMB Share…* (Q49).

<!-- quiz -->
? Owner trên storage account có mở được dữ liệu trong share SMB không?
- Có, vì Owner có mọi quyền
+ Không, Owner là quyền control plane; cần role Storage File Data SMB Share…
- Có, nếu storage account join domain
= Quyền dữ liệu SMB là role riêng (Q49).
<!-- /quiz -->
