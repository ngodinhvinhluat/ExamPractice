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

## 2. Kết nối tới host Entra-joined từ thiết bị không cùng tenant hoặc không join Entra

| RDP property | Tác dụng |
|---|---|
| `targetisaadjoined:i:1` | Cho phép đăng nhập bằng username/password từ thiết bị **không** join Entra (Linux, macOS, Android, máy đã registered) (Q261, Q289, Q300) |
| `enablerdsaadauth:i:1` | Bật **Microsoft Entra authentication / SSO** |

**SSO:** bật Entra authentication cho RDP bằng cách sửa `remoteDesktopSecurityConfiguration` trên service principal **Windows Cloud Login** (và Microsoft Remote Desktop) (Q173).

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

## 4. Phương thức xác thực

- **Number matching** là tính năng của **Microsoft Authenticator**, cấu hình ở Entra admin center → Authentication methods (Q100). User không thuộc policy MFA thì không bị hỏi (Q97).
- **Certificate-based authentication**: chỉ nhóm được target mới dùng được (Q118).
- Tenant mới có **Security defaults**. Phải tắt trước khi dùng Conditional Access.

## 5. Hiệu năng xác thực (case Litware)

Host join AD on-prem ở nhiều region Azure → đặt **DC ghi được** trên Azure VM ở mỗi region và tạo **AD site** tương ứng. RODC không hợp vì cần ghi khi join domain (Q321, Q333).
