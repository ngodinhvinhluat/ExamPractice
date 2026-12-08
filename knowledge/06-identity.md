# Danh tính, join domain và Conditional Access
<!-- refs: prereq entrajoin sso aadds aaddspwd aaddsdns aaddsadmin entraconnect ca califetime cagrant cadevice mfa -->

## 1. Ba kiểu join cho session host

| Kiểu | Người dùng đăng nhập được | Ghi chú |
|---|---|---|
| **AD DS** (domain on-prem, DC trên Azure VM hoặc qua VPN) | Chỉ **hybrid identity**: tài khoản AD được sync lên Entra ID bằng Entra Connect/Cloud Sync | User cloud-only và guest **không** đăng nhập được (Q103, Q111) |
| **Microsoft Entra Domain Services** (managed domain) | User trong Entra ID, kể cả cloud-only, **sau khi có password hash** | Cloud-only có từ trước phải **đổi mật khẩu** để sinh hash (Q40). Người join máy: thành viên **AAD DC Administrators**. GPO có sẵn: **AADDC Users / AADDC Computers** |
| **Microsoft Entra joined** | User Entra (cloud-only lẫn hybrid) | Cần role **Virtual Machine User Login** (hoặc Administrator Login) (Q268). FSLogix trên Azure Files dùng **Entra Kerberos**, trước đây yêu cầu user hybrid. |

![Kiểu join của host quyết định nguồn tài khoản nào đăng nhập được.](diagrams/join-types.svg)

**Mẹo:** câu hỏi "user nào đăng nhập được" thì nhìn vào **kiểu join của host** và **nguồn gốc user** (synced, cloud-only, guest).

<!-- quiz -->
? Session host join AD DS on-prem. Người dùng nào đăng nhập được?
+ User hybrid, sync từ AD bằng Entra Connect
- User cloud-only trong Entra ID
- Guest B2B
= Host AD DS chỉ nhận tài khoản có trong AD, tức user hybrid (Q103, Q111).
? Host join Entra Domain Services. User cloud-only tạo từ trước không đăng nhập được. Làm gì?
- Gán role Virtual Machine User Login
+ Cho user đổi mật khẩu để sinh password hash
- Thêm user vào AAD DC Administrators
= Entra DS cần password hash. User có từ trước phải đổi mật khẩu (Q40).
? Host Microsoft Entra joined. Người dùng cần role gì trên VM để đăng nhập Windows?
+ Virtual Machine User Login
- Desktop Virtualization Contributor
- Reader
= Host Entra-joined cần Virtual Machine User Login hoặc Administrator Login (Q268).
<!-- /quiz -->

## 2. Kết nối tới host Entra-joined từ thiết bị không cùng tenant hoặc không join Entra

| RDP property | Tác dụng |
|---|---|
| `targetisaadjoined:i:1` | Cho phép đăng nhập bằng username/password từ thiết bị **không** join Entra (Linux, macOS, Android, máy đã registered) (Q261, Q289, Q300) |
| `enablerdsaadauth:i:1` | Bật **Microsoft Entra authentication / SSO** |

**SSO:** bật Entra authentication cho RDP bằng cách sửa `remoteDesktopSecurityConfiguration` trên service principal **Windows Cloud Login** (và Microsoft Remote Desktop) (Q173).

<!-- quiz -->
? Máy macOS không join Entra cần kết nối tới host Entra-joined. Dùng RDP property nào?
+ `targetisaadjoined:i:1`
- `enablerdsaadauth:i:0`
- `redirectclipboard:i:1`
= `targetisaadjoined:i:1` cho đăng nhập bằng username/password từ thiết bị không join Entra (Q261).
<!-- /quiz -->

## 3. Conditional Access cho AVD

| Muốn | Cấu hình |
|---|---|
| Bắt **MFA** | Target resources: **Azure Virtual Desktop** → **Grant: Require MFA** (Q20, Q66) |
| **Xác thực lại sau N giờ** | **Session: Sign-in frequency** (Q24, Q96, Q168) |
| Thiết bị phải **compliant** | Grant: Require device to be marked as compliant (cùng mục Grant với MFA) (Q110) |
| Chỉ từ văn phòng/quốc gia nhất định | **Named locations** + Conditions: Locations (Q108, Q142) |
| Chỉ áp dụng khi dùng **trình duyệt** | Conditions: **Client apps → Browser** (Q101, Q117) |
| Bắt **passwordless/phishing-resistant** | Grant: **Require authentication strength** (Q115) |

**Các app trong Target resources:**
- **Azure Virtual Desktop** (9cdead84-…): subscribe feed và kết nối.
- **Microsoft Remote Desktop / Windows Cloud Login**: xác thực vào session host khi bật **SSO** (Q84).

![Sign-in frequency là khoảng thời gian không phải xác thực lại. Lần đầu và sau khi hết hạn thì bị hỏi.](diagrams/ca-timeline.svg)

**Tính thời điểm bị hỏi MFA (Q72):** lần subscribe đầu tiên thì có. Kết nối trong vòng sign-in frequency thì không. Quá thời hạn thì có. Exchange Online không nằm trong Target resources thì policy không áp dụng (Q67).

<!-- quiz -->
? Bắt người dùng xác thực lại mỗi 8 giờ khi dùng AVD. Cấu hình gì trong Conditional Access?
- Grant: Require MFA
+ Session: Sign-in frequency 8 giờ
- Conditions: Locations
= Sign-in frequency quy định bao lâu thì phải xác thực lại (Q24, Q96).
? Chỉ bắt MFA khi người dùng vào AVD bằng trình duyệt. Dùng điều kiện nào?
+ Conditions: Client apps → Browser
- Conditions: Device platforms
- Session: Sign-in frequency
= Client apps phân biệt trình duyệt với app desktop/mobile (Q101, Q117).
<!-- /quiz -->

## 4. Phương thức xác thực

- **Number matching** là tính năng của **Microsoft Authenticator**, cấu hình ở Entra admin center → Authentication methods (Q100). User không thuộc policy MFA thì không bị hỏi (Q97).
- **Certificate-based authentication**: chỉ nhóm được target mới dùng được (Q118).
- Tenant mới có **Security defaults**. Phải tắt trước khi dùng Conditional Access.

<!-- quiz -->
? Tenant mới tạo, muốn dùng Conditional Access. Phải làm gì trước?
+ Tắt Security defaults
- Bật per-user MFA cho mọi người
- Tạo named location
= Security defaults và Conditional Access không dùng cùng lúc.
<!-- /quiz -->

## 5. Hiệu năng xác thực (case Litware)

Host join AD on-prem ở nhiều region Azure → đặt **DC ghi được** trên Azure VM ở mỗi region và tạo **AD site** tương ứng. RODC không hợp vì cần ghi khi join domain (Q321, Q333).

<!-- quiz -->
? Host join AD on-prem ở nhiều region Azure. Cải thiện hiệu năng xác thực thế nào?
+ Đặt DC ghi được trên Azure VM ở mỗi region và tạo AD site
- Đặt RODC ở mỗi region
- Tăng size VM của session host
= RODC không hợp vì join domain cần ghi vào AD (Q321, Q333).
<!-- /quiz -->
