# Role RBAC của Azure Virtual Desktop
<!-- refs: rbac rbacbuiltin customrole pim -->

Quyền trong Azure được cấp bằng **RBAC**: gán một **role** (vai trò, tức tập quyền) cho một **người, nhóm hoặc service principal**, tại một **scope** (phạm vi: subscription, resource group hay một tài nguyên cụ thể). AVD có bộ role built-in riêng, mỗi role gắn với một loại đối tượng của AVD: host pool, application group, workspace, session host hay phiên người dùng. Đề hay hỏi "role nào **ít quyền nhất** mà vẫn làm được việc X". Bài này giới thiệu các role theo nhóm, rồi đưa ra cách chọn từng bước.

## 1. Các role built-in, xếp theo nhóm

![Mỗi role gắn với một loại đối tượng. Người dùng cuối chỉ cần Desktop Virtualization User trên app group.](diagrams/rbac-scope.svg)

Các role của AVD chia thành bốn nhóm theo mục đích:

**Người dùng cuối.** Chỉ có một role: **Desktop Virtualization User**, gán trên **application group**. Role này cho phép người dùng thấy và mở desktop hoặc app trong app group đó (Q73, Q129). Nếu session host là Entra-joined, người dùng còn cần **Virtual Machine User Login** (hoặc Administrator Login) trên máy để đăng nhập vào Windows.

**Quản trị toàn bộ AVD.**
- **Desktop Virtualization Contributor**: làm được mọi việc trên tài nguyên AVD (pool, app group, workspace, session host), nhưng **không gán role cho người khác** và **không tạo VM**.
- **Desktop Virtualization Reader**: chỉ xem mọi tài nguyên AVD.

**Quản trị từng loại đối tượng.** Mỗi đối tượng có role Contributor (quản lý) và thường có Reader (chỉ xem) riêng:

| Role | Làm được | Không làm được |
|---|---|---|
| **Host Pool Contributor** | Quản lý host pool, kể cả **RDP Properties**, tạo registration token | Tạo VM, cần thêm *Virtual Machine Contributor* (Q331, Q324) |
| **Application Group Contributor** | Quản lý app group và ứng dụng trong đó | **Gán người dùng**, cần thêm *User Access Administrator* (Q58, Q337) |
| **Application Group Reader** | Xem app group và ứng dụng | |
| **Workspace Contributor** | Quản lý workspace, đăng ký app group vào workspace | (Q335) |

**Vận hành hằng ngày.**
- **Session Host Operator**: xem và xóa session host, bật drain mode. Không có quyền ghi host pool nên **không thêm máy qua portal được**. Ngoài portal thì vẫn thêm được nếu có token hợp lệ (Q74).
- **User Session Operator**: gửi tin nhắn, ngắt kết nối, đăng xuất phiên người dùng. Không tự kết nối vào desktop được (Q51).

**Dành cho service principal "Azure Virtual Desktop"** để AVD tự bật/tắt máy:
- **Desktop Virtualization Power On Contributor**: chỉ bật máy, dùng cho Start VM on Connect.
- **Desktop Virtualization Power On Off Contributor**: bật và tắt máy, dùng cho scaling plan.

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

## 2. Chọn role ít quyền nhất trong bốn bước

Khi đề mô tả một người cần làm một việc, đi qua bốn câu hỏi:

1. **Việc đó tác động lên đối tượng nào?** Host pool, app group, workspace hay phiên người dùng. Câu trả lời cho biết dùng nhóm role nào.
2. **Cần làm ở mức nào?** Chỉ xem thì Reader, quản lý thì Contributor, thao tác vận hành thì Operator.
3. **Có cần gán quyền cho người khác không?** Các role Contributor của AVD không gán quyền được. Cần thêm **User Access Administrator**.
4. **Có cần tạo VM không?** Các role AVD không tạo VM được. Cần thêm **Virtual Machine Contributor**.

Ví dụ: "admin quản lý app group và tự gán người dùng vào app group" → đối tượng là app group, mức quản lý, có gán quyền → **Application Group Contributor + User Access Administrator**.

**Thử tay:** chọn role ít quyền nhất cho từng tình huống.

<!-- widget: rbac -->

<!-- quiz -->
? Application Group Contributor có gán người dùng vào app group được không?
- Được
+ Không, cần thêm User Access Administrator
- Được, nếu là app group Desktop
= Gán quyền cho người khác cần User Access Administrator (Q58, Q337).
<!-- /quiz -->

## 3. Role ngoài AVD hay gặp trong đề

- Quản lý bảo mật toàn tenant trong Defender for Cloud dùng Entra role **Security Administrator**. Người gán được role này là **Privileged Role Administrator** (Q77).
- Owner hoặc Contributor trên storage account chỉ là quyền **control plane** (quản lý tài nguyên), **không** cho phép đọc ghi dữ liệu trong share SMB. Quyền dữ liệu phải dùng role riêng *Storage File Data SMB Share…* (Q49). Chi tiết ở bài FSLogix.

<!-- quiz -->
? Owner trên storage account có mở được dữ liệu trong share SMB không?
- Có, vì Owner có mọi quyền
+ Không, Owner là quyền control plane; cần role Storage File Data SMB Share…
- Có, nếu storage account join domain
= Quyền dữ liệu SMB là role riêng (Q49).
<!-- /quiz -->
