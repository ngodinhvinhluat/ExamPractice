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
| **Application Group Contributor** | Quản lý app group và ứng dụng trong đó | **Gán người dùng**, cần thêm *User Access Administrator* (Q58, Q337, Q354) |
| **Application Group Reader** | Xem app group và ứng dụng | |
| **Workspace Contributor** | Quản lý workspace, đăng ký app group vào workspace | (Q335) |

**Vận hành hằng ngày.**
- **Session Host Operator**: xem và xóa session host, bật drain mode. Không có quyền ghi host pool nên **không thêm máy qua portal được**. Ngoài portal thì vẫn thêm được nếu có token hợp lệ (Q74).
- **User Session Operator**: gửi tin nhắn, ngắt kết nối, đăng xuất phiên người dùng. Không tự kết nối vào desktop được (Q51, Q354).

**Dành cho service principal "Azure Virtual Desktop"** để AVD tự bật/tắt máy:
- **Desktop Virtualization Power On Contributor**: chỉ bật máy, dùng cho Start VM on Connect.
- **Desktop Virtualization Power On Off Contributor**: bật và tắt máy, dùng cho scaling plan.

Ngoài hai role trên, **app attach** cũng cần gán quyền cho service principal: role **Reader and Data Access** trên storage account, khi image nằm ở Azure Files và host là Entra-joined. Vì vậy khi đề hỏi tính năng nào cần gán role cho service principal thì nghĩ tới **autoscale, Start VM on Connect, app attach** (Q346).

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

Hai bẫy ngược chiều về role chung của Azure:
- **Owner** có mọi quyền, kể cả sửa host pool và gán scaling plan cho pool, nên Owner trên subscription **làm được** (Q294). Theo least privilege thì *Desktop Virtualization Contributor* cũng đủ.
- **User Access Administrator** chỉ quản lý việc gán quyền, **không** có quyền ghi lên host pool hay scaling plan, nên một mình nó **không làm được** (Q295).
- Đề hỏi ai tạo được host pool mới: người có **Desktop Virtualization Contributor** hoặc **Host Pool Contributor**. Muốn tạo cả VM thì thêm Virtual Machine Contributor, còn join domain thì cần tài khoản có quyền trong AD như Domain Admins (Q332).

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

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Group1 có User Session Operator trên Pool1 và Virtual Machine User Login trên VM, nhưng không được gán app group. User1 (thuộc Group1) kết nối được không?
@ 51
+ Không
- Có, nhờ Virtual Machine User Login
- Có, nhờ User Session Operator
= Kết nối cần **Desktop Virtualization User** trên **app group**. Hai role kia chỉ quản trị phiên và đăng nhập VM Entra joined.
? User1 cần tạo RemoteApp app group (least privilege). Role nào?
@ 58
- Desktop Virtualization Contributor
+ Desktop Virtualization Application Group Contributor
- Desktop Virtualization User
- Owner
= Application Group Contributor chỉ quản lý app group. Contributor bao toàn bộ AVD, quá rộng.
? Cho nhóm pilot truy cập desktop của pool 10 VM. Làm gì?
@ 73
- Tạo role definition mới
- Thêm họ vào nhóm Remote Desktop Users trên từng VM
+ Gán role Desktop Virtualization User trên application group
- Thêm họ vào Administrators cục bộ
= Quyền vào AVD = gán **Desktop Virtualization User** trên **app group**.
? Admin1 đã có Virtual Machine Contributor. Cần thêm session host vào Pool1 (least privilege). Hai việc nào?
@ 74
+ Gán Desktop Virtualization Session Host Operator trên Pool1 và tạo registration token
- Gán Host Pool Contributor và Owner
- Thêm Admin1 vào AAD DC Administrators
= VM mới cần **registration token** khi cài agent; Session Host Operator đủ để quản lý session host.
? Chỉ thành viên nhóm AVDusers được mở phiên vào host pool. Làm gì?
@ 129
- Gán role cho AVDusers trên host pool
- Thêm AVDusers vào Remote Desktop Users trên mỗi host
+ Gán AVDusers vào application group
= Quyền mở phiên đến từ việc gán vào **app group**.
? Admin1 (Desktop Virtualization Contributor trên Sub1) cần gán Scaling1 cho Pool1. Giải pháp "gán User Access Administrator cho Admin1" có đạt không?
@ 295
- Có
+ Không
= User Access Administrator chỉ quản lý role assignment, không ghi lên host pool/scaling plan. Gán Owner cho Admin1 thì đạt (Q294); gán Owner cho service principal thì không (Q293).
? User1 chỉ thấy thông tin giới hạn trong Security Center, cần quản lý bảo mật cả tenant (least privilege). Gán gì?
@ 77
+ Role Entra Security Administrator ở cấp tenant
- Role Azure Owner trên từng subscription
- Role Global Administrator
= Tầm nhìn cả tenant cần role **Entra** Security Administrator. Global Admin quá rộng.
? Hai tính năng nào cần gán role Azure cho **service principal của AVD**?
@ 346
- Universal Print và device redirection
+ Autoscale và app attach
- AVD Insights và Universal Print
= Autoscale tự bật tắt VM, app attach đọc image trên storage account, nên service principal của AVD cần quyền.
? User1 đã có Application Group Contributor trên AG1. Cần thêm role nào để **gán người dùng** vào AG1?
@ 354
- Desktop Virtualization User Session Operator
- Privileged Role Administrator
+ User Access Administrator
= Role Contributor của AVD không gán quyền được. Privileged Role Administrator chỉ gán role của Entra ID.
<!-- /quiz -->
