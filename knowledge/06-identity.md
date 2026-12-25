# Danh tính, join domain và Conditional Access
<!-- refs: prereq entrajoin sso aadds aaddspwd aaddsdns aaddsadmin entraconnect ca califetime cagrant cadevice mfa -->

Khi người dùng mở AVD, họ đăng nhập hai lần ở hai nơi: lần đầu vào **Microsoft Entra ID** để thấy danh sách desktop và app, lần sau vào **Windows trên session host**. Lần thứ hai chỉ thành công nếu session host nhận ra tài khoản của họ, và điều đó phụ thuộc vào việc session host được **join vào đâu**. Bài này bắt đầu từ ba kiểu join, rồi đến cách kết nối từ thiết bị lạ, Conditional Access để kiểm soát đăng nhập, các phương thức xác thực, và cuối cùng là hiệu năng xác thực.

## 1. Ba kiểu join cho session host

Mỗi session host phải thuộc về một hệ thống quản lý danh tính để biết ai được đăng nhập. Có ba lựa chọn:

**AD DS (Active Directory truyền thống).** Session host join vào domain của công ty, với DC đặt trên Azure VM hoặc nối qua VPN về văn phòng. Máy chỉ nhận tài khoản có trong AD. Vì người dùng cũng phải đăng nhập Entra ID ở bước đầu, tài khoản phải tồn tại ở **cả hai nơi**, tức là **tài khoản hybrid**: tạo trong AD rồi đồng bộ lên Entra ID bằng Entra Connect hoặc Cloud Sync. Tài khoản chỉ có trên cloud (cloud-only) và khách (guest) **không đăng nhập được** (Q103, Q111).

**Microsoft Entra Domain Services (managed domain).** Microsoft dựng sẵn một domain được quản lý, lấy người dùng từ Entra ID, kể cả tài khoản cloud-only. Domain này cần **password hash** của người dùng. Tài khoản cloud-only tạo từ trước khi bật dịch vụ chưa có hash, nên người dùng phải **đổi mật khẩu** một lần (Q40). Người được phép join máy vào domain là thành viên nhóm **AAD DC Administrators**. Domain có sẵn hai GPO là **AADDC Users** và **AADDC Computers**.

**Microsoft Entra joined.** Session host join thẳng vào Entra ID, không cần domain nào. Cả tài khoản cloud-only lẫn hybrid đều đăng nhập được, và Microsoft nay hỗ trợ cả **tài khoản khách (guest, external identity)**, nên đề hỏi "ai đăng nhập được host Entra joined" thì chọn cả guest (Q111). Điều kiện chung là người dùng có role **Virtual Machine User Login** (hoặc Administrator Login) trên máy (Q268). Lưu ý khi dùng FSLogix trên Azure Files: host Entra-joined dùng **Entra Kerberos**, và trước đây chỉ hỗ trợ tài khoản hybrid.

![Kiểu join của host quyết định nguồn tài khoản nào đăng nhập được.](diagrams/join-types.svg)

**Mẹo:** câu hỏi "người dùng nào đăng nhập được" thì xét hai thứ: **kiểu join của host** và **nguồn gốc tài khoản** (đồng bộ từ AD, cloud-only hay guest).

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

## 2. Kết nối tới host Entra-joined từ thiết bị không join Entra

Với host Entra-joined, mặc định client phải chạy trên thiết bị cũng join (hoặc đăng ký) cùng Entra ID thì mới xác thực được vào Windows. Khi người dùng dùng máy Linux, macOS, Android hay máy cá nhân không join Entra, cần thêm RDP property trên host pool:

| RDP property | Tác dụng |
|---|---|
| `targetisaadjoined:i:1` | Cho phép đăng nhập bằng username/password từ thiết bị **không** join Entra (Q261, Q289, Q300) |
| `enablerdsaadauth:i:1` | Bật **Microsoft Entra authentication**, cũng là cách để có **single sign-on (SSO)** |

Để SSO hoạt động, còn phải bật Entra authentication cho RDP bằng cách sửa `remoteDesktopSecurityConfiguration` trên service principal **Windows Cloud Login** (và Microsoft Remote Desktop) (Q173).

<!-- quiz -->
? Máy macOS không join Entra cần kết nối tới host Entra-joined. Dùng RDP property nào?
+ `targetisaadjoined:i:1`
- `enablerdsaadauth:i:0`
- `redirectclipboard:i:1`
= `targetisaadjoined:i:1` cho đăng nhập bằng username/password từ thiết bị không join Entra (Q261).
<!-- /quiz -->

## 3. Conditional Access cho AVD

**Conditional Access** (CA) là các chính sách dạng "**nếu** người dùng thỏa điều kiện X **thì** yêu cầu Y". Mỗi chính sách có ba phần: **áp cho ai và ứng dụng nào** (Assignments, Target resources), **trong điều kiện nào** (Conditions), và **yêu cầu gì** (Grant hoặc Session). Với AVD, các yêu cầu hay gặp ghép với các phần đó như sau:

| Muốn | Cấu hình |
|---|---|
| Bắt **MFA** khi vào AVD | Target resources: **Azure Virtual Desktop** → **Grant: Require MFA** (Q20, Q66) |
| **Xác thực lại sau N giờ** | **Session: Sign-in frequency** (Q24, Q95, Q96, Q168, Q336). Target resources (tên cũ Cloud apps) chọn **Azure Virtual Desktop** |
| Thiết bị phải **compliant** | Grant: Require device to be marked as compliant, cùng mục Grant với MFA (Q110) |
| Chỉ cho phép từ văn phòng hoặc quốc gia nhất định | **Named locations** + Conditions: Locations (Q108, Q142) |
| Chỉ áp dụng khi dùng **trình duyệt** | Conditions: **Client apps → Browser** (Q101, Q117, Q345) |
| Bắt **passwordless/phishing-resistant** | Grant: **Require authentication strength** (Q115) |

Trong Target resources có hai ứng dụng liên quan tới AVD, đừng nhầm:
- **Azure Virtual Desktop** (9cdead84-…): dùng khi người dùng tải feed và kết nối. Bắt MFA cho AVD thì chọn ứng dụng này. Nếu đề không cho chọn từng ứng dụng thì **All resources** (tên cũ *All cloud apps*) cũng bao gồm nó (Q345).
- **Microsoft Remote Desktop / Windows Cloud Login**: dùng khi xác thực vào session host lúc đã bật **SSO** (Q84).

![Sign-in frequency là khoảng thời gian không phải xác thực lại. Lần đầu và sau khi hết hạn thì bị hỏi.](diagrams/ca-timeline.svg)

**Tính thời điểm bị hỏi MFA (Q72):** lần đầu tiên tải feed thì bị hỏi. Kết nối lại trong khoảng sign-in frequency thì không bị hỏi. Quá khoảng đó thì bị hỏi lại. Ứng dụng nào không nằm trong Target resources (ví dụ Exchange Online) thì chính sách không áp dụng (Q67).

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

Conditional Access quyết định **khi nào** phải xác thực mạnh. Còn **bằng cách nào** thì cấu hình ở Authentication methods:

- **Number matching** là tính năng của **Microsoft Authenticator**, bật trong Entra admin center → Authentication methods (Q100). Người dùng không nằm trong chính sách MFA nào thì không bị hỏi (Q97).
- **Certificate-based authentication**: chỉ nhóm được chọn (target) mới dùng được (Q118).
- Tenant mới tạo có sẵn **Security defaults**. Muốn dùng Conditional Access thì phải tắt Security defaults trước, vì hai thứ không dùng chung được.

<!-- quiz -->
? Tenant mới tạo, muốn dùng Conditional Access. Phải làm gì trước?
+ Tắt Security defaults
- Bật per-user MFA cho mọi người
- Tạo named location
= Security defaults và Conditional Access không dùng cùng lúc.
<!-- /quiz -->

## 5. Hiệu năng xác thực khi có nhiều region (case Litware)

Khi session host join AD on-prem và đặt ở nhiều region Azure, mỗi lần đăng nhập máy phải hỏi DC. Nếu DC ở xa thì đăng nhập chậm. Cách xử lý là đặt **DC ghi được** trên Azure VM ở **mỗi region** và tạo **AD site** tương ứng để máy tìm DC gần nhất. **RODC** (DC chỉ đọc) không hợp, vì join máy vào domain cần ghi vào AD (Q321, Q333).

<!-- quiz -->
? Host join AD on-prem ở nhiều region Azure. Cải thiện hiệu năng xác thực thế nào?
+ Đặt DC ghi được trên Azure VM ở mỗi region và tạo AD site
- Đặt RODC ở mỗi region
- Tăng size VM của session host
= RODC không hợp vì join domain cần ghi vào AD (Q321, Q333).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Admin1 đã tạo Azure AD DS aaddscontoso.com và muốn dùng chính Admin1 để join session host. Làm gì trước?
@ 40
+ Thêm Admin1 vào nhóm AAD DC Administrators
- Gán Admin1 role Global Administrator
- Tạo OU mới trong managed domain
- Bật Password Hash Sync
= Tài khoản join phải thuộc **AAD DC Administrators**. Tài khoản cloud-only có từ trước còn phải đổi mật khẩu.
? Policy1 (Group1) phải bắt MFA; Policy2 (Group2) phải bắt xác thực lại mỗi 8 giờ. Cấu hình ở đâu?
@ 20
+ Policy1: Grant controls, Policy2: Session controls (Sign-in frequency)
- Policy1: Session controls, Policy2: Grant controls
- Cả hai: Conditions
= **Grant** = điều kiện cấp quyền (MFA). **Session** = điều khiển phiên (sign-in frequency).
? Policy1 bắt MFA cho User1 với cloud app Azure Virtual Desktop, không có condition. Mở Exchange Online từ trong phiên AVD có bị hỏi MFA bởi Policy1 không?
@ 67
- Có
+ Không
= Policy chỉ áp cho cloud app được chọn. Exchange Online không nằm trong Policy1.
? Cấu hình idle session timeout cho host join Azure AD DS. Sửa GPO AADDC Computers từ một máy đã join domain có đạt không?
@ 69
+ Có
- Không
= *Session Time Limits* có trong Computer Configuration, áp qua GPO **AADDC Computers**.
? Bắt MFA khi người dùng xác thực vào session host có SSO. Chọn cloud app nào trong Conditional Access?
@ 84
- Azure Virtual Desktop
+ Microsoft Remote Desktop (nay là Windows Cloud Login)
- Microsoft Graph
= *Azure Virtual Desktop* dùng khi subscribe feed; *Microsoft Remote Desktop* dùng khi đăng nhập host bằng Entra SSO.
? Muốn dùng number matching khi xác thực vào Pool1. Phương thức và nơi cấu hình?
@ 100
+ Microsoft Authenticator, trong Microsoft Entra admin center
- SMS, trong Intune
- OATH token, trong host pool
= Number matching là tính năng push của **Authenticator**, cấu hình ở Authentication methods của Entra.
? Host join AD DS contoso.com. User1 sync từ AD, User2 cloud-only, User3 là guest Fabrikam; cả ba được gán app group. Ai đăng nhập được?
@ 103
+ Chỉ User1
- User1 và User2
- Cả ba
= Host join AD DS cần **danh tính hybrid** có tài khoản trong AD.
? Người dùng phải xác thực lại mỗi 6 giờ khi dùng AVD. Làm gì trước tiên?
@ 96
+ Tạo Conditional Access policy
- Cấu hình Authentication methods policy
- Bật per-user MFA
= Sign-in frequency là session control của **Conditional Access**.
? Policy phải ép phương thức xác thực mạnh cụ thể (ví dụ phishing-resistant) khi dùng trình duyệt. Grant control nào?
@ 117
- Require multifactor authentication
+ Require authentication strength
- Require compliant device
= *Authentication strength* ép loại phương thức cụ thể. Require MFA chấp nhận mọi phương thức MFA.
? Pool2 có host Microsoft Entra joined. User1 cloud-only và User2 hybrid có đăng nhập được không?
@ 111
+ Cả hai đều được
- Chỉ User2
- Chỉ User1
= Host Entra joined chấp nhận user Entra member, và nay cả guest (external identity). Host join AD DS (Pool1) thì chỉ user hybrid.
? Chỉ cho người dùng từ mạng on-premises (có site-to-site VPN và Azure Firewall) kết nối AVD, ít công nhất. Cấu hình gì?
@ 142
+ Conditional Access với named location
- Rule trên Azure Firewall
- NSG trên subnet session host
- User-defined route
= Client tới AVD qua gateway của Microsoft, không qua VNet. Chỉ **Conditional Access** lọc được theo vị trí.
<!-- /quiz -->
