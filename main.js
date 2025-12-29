// 主页面JavaScript - 车辆租赁管理系统

// 全局变量
let selectedVehiclePlate = null;
let selectedRentalId = null;
let selectedCustomerId = null;
let selectedDriverId = null;
let selectedUserId = null;

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', function() {
    showTab('dashboard');
    loadDashboard();
});

// ========== 侧边栏切换 ==========
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.toggle('show');
}

// ========== 标签页切换 ==========
function showTab(tabName) {
    // 隐藏所有标签页内容
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });

    // 移除所有导航项的active状态
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });

    // 显示选中的标签页
    const tabContent = document.getElementById(tabName);
    if (tabContent) {
        tabContent.classList.add('active');
    }

    // 激活对应的导航项
    const navItem = document.querySelector(`[data-tab="${tabName}"]`);
    if (navItem) {
        navItem.classList.add('active');
    }

    // 更新页面标题
    const titles = {
        'dashboard': '仪表盘',
        'vehicles': '车辆管理',
        'rentals': '租赁管理',
        'customers': '客户管理',
        'drivers': '司机管理',
        'reports': '报表统计',
        'users': '用户管理'
    };
    document.getElementById('pageTitle').textContent = titles[tabName] || '车辆租赁管理系统';

    // 根据标签页加载数据
    switch(tabName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'vehicles':
            loadVehicles();
            break;
        case 'rentals':
            loadRentals();
            break;
        case 'customers':
            loadCustomers();
            break;
        case 'drivers':
            loadDrivers();
            break;
        case 'reports':
            loadReports();
            break;
        case 'users':
            loadUsers();
            break;
    }
}

// ========== 工具函数 ==========
function escapeHtml(text) {
    if (text === null || text === undefined) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    return dateStr;
}

function formatMoney(amount) {
    if (!amount) return '0.00';
    return parseFloat(amount).toFixed(2);
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastBody = document.getElementById('toastBody');
    toastBody.textContent = message;

    // 设置Toast样式
    toast.className = 'toast';
    if (type === 'success') {
        toast.classList.add('bg-success', 'text-white');
    } else if (type === 'error') {
        toast.classList.add('bg-danger', 'text-white');
    } else {
        toast.classList.add('bg-info', 'text-white');
    }

    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
}

// ========== 仪表盘 ==========
async function loadDashboard() {
    try {
        // 加载统计数据
        const vehiclesResponse = await fetch('/api/vehicles');
        const vehiclesData = await vehiclesResponse.json();
        if (vehiclesData.success) {
            document.getElementById('statVehicles').textContent = vehiclesData.data.length;
        }

        const rentalsResponse = await fetch('/api/rentals?status=进行中');
        const rentalsData = await rentalsResponse.json();
        if (rentalsData.success) {
            document.getElementById('statRentals').textContent = rentalsData.data.length;
        }

        const customersResponse = await fetch('/api/customers');
        const customersData = await customersResponse.json();
        if (customersData.success) {
            document.getElementById('statCustomers').textContent = customersData.data.length;
        }

        const statsResponse = await fetch('/api/reports/rental-statistics');
        const statsData = await statsResponse.json();
        if (statsData.success) {
            document.getElementById('statRevenue').textContent = '¥' + formatMoney(statsData.data.total_revenue || 0);
        }

        // 加载最近租赁记录
        const recentResponse = await fetch('/api/rentals');
        const recentData = await recentResponse.json();
        if (recentData.success) {
            displayRecentRentals(recentData.data.slice(0, 5));
        }
    } catch (error) {
        console.error('加载仪表盘失败:', error);
    }
}

function displayRecentRentals(rentals) {
    const tbody = document.getElementById('recentRentalsBody');

    if (rentals.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = rentals.map(r => `
        <tr>
            <td>${r.rental_id}</td>
            <td>${escapeHtml(r.plate_number)}</td>
            <td>${escapeHtml(r.customer_name || '')}</td>
            <td>${formatDate(r.start_date)}</td>
            <td><span class="status-badge ${r.status === '进行中' ? 'active' : 'completed'}">${escapeHtml(r.status)}</span></td>
        </tr>
    `).join('');
}

// ========== 车辆管理 ==========
async function loadVehicles() {
    const tbody = document.getElementById('vehiclesTableBody');
    tbody.innerHTML = '<tr><td colspan="7" class="loading">加载中...</td></tr>';

    try {
        const keyword = document.getElementById('vehicleSearchInput')?.value || '';
        const status = document.getElementById('vehicleStatusFilter')?.value || '';
        const url = `/api/vehicles?keyword=${encodeURIComponent(keyword)}&status=${encodeURIComponent(status)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayVehicles(data.data);
        } else {
            const colCount = userType.includes('管理员') ? 8 : 7;
            tbody.innerHTML = `<tr><td colspan="${colCount}" class="text-center">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        const colCount = userType.includes('管理员') ? 8 : 7;
        tbody.innerHTML = `<tr><td colspan="${colCount}" class="text-center">网络错误，请稍后重试</td></tr>`;
    }
}

function displayVehicles(vehicles) {
    const tbody = document.getElementById('vehiclesTableBody');
    const userType = window.USER_TYPE || '';
    const canEdit = userType.includes('管理员');

    if (vehicles.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = vehicles.map(v => {
        const statusClass = v.vehicle_status === '可用' ? 'available' :
                          v.vehicle_status === '已租' ? 'rented' :
                          v.vehicle_status === '维修中' ? 'maintenance' : '';

        let actions = '';
        if (canEdit) {
            actions = `
                <button class="btn btn-sm btn-primary" onclick="editSelectedVehicle('${v.plate_number}')">
                    <i class="bi bi-pencil"></i>
                </button>
                ${userType === '系统管理员' ? `
                <button class="btn btn-sm btn-danger" onclick="deleteSelectedVehicle('${v.plate_number}')">
                    <i class="bi bi-trash"></i>
                </button>
                ` : ''}
            `;
        }

        return `
            <tr onclick="selectVehicle('${v.plate_number}')" data-plate="${v.plate_number}">
                <td><strong>${escapeHtml(v.plate_number)}</strong></td>
                <td>${escapeHtml(v.vehicle_type)}</td>
                <td>${escapeHtml(v.vehicle_name)}</td>
                <td>¥${formatMoney(v.price)}</td>
                <td>${formatDate(v.purchase_date)}</td>
                <td><span class="status-badge ${statusClass}">${escapeHtml(v.vehicle_status)}</span></td>
                <td>¥${formatMoney(v.rental_rate)}/天</td>
                ${canEdit ? `<td>${actions}</td>` : ''}
            </tr>
        `;
    }).join('');
}

function selectVehicle(plateNumber) {
    document.querySelectorAll('#vehiclesTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });
    const row = document.querySelector(`tr[data-plate="${plateNumber}"]`);
    if (row) {
        row.classList.add('selected');
        selectedVehiclePlate = plateNumber;
    }
}

function editSelectedVehicle(plateNumber) {
    selectedVehiclePlate = plateNumber || selectedVehiclePlate;
    if (!selectedVehiclePlate) {
        showToast('请先选择要修改的车辆！', 'error');
        return;
    }
    showToast('修改车辆功能需要实现模态框', 'info');
}

function deleteSelectedVehicle(plateNumber) {
    selectedVehiclePlate = plateNumber || selectedVehiclePlate;
    if (!selectedVehiclePlate) {
        showToast('请先选择要删除的车辆！', 'error');
        return;
    }
    if (!confirm(`确定要删除车牌号为 "${selectedVehiclePlate}" 的车辆吗？`)) {
        return;
    }

    fetch(`/api/vehicles/${selectedVehiclePlate}`, {
        method: 'DELETE'
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast('删除成功！', 'success');
            loadVehicles();
        } else {
            showToast(data.message || '删除失败！', 'error');
        }
    })
    .catch(error => {
        showToast('网络错误，请稍后重试！', 'error');
    });
}

function handleVehicleSearch() {
    loadVehicles();
}

function showAddVehicleModal() {
    // 这里应该显示添加车辆的模态框
    showToast('添加车辆功能需要实现模态框', 'info');
}


// ========== 租赁管理 ==========
async function loadRentals() {
    const tbody = document.getElementById('rentalsTableBody');
    tbody.innerHTML = '<tr><td colspan="12" class="loading">加载中...</td></tr>';

    try {
        const keyword = document.getElementById('rentalSearchInput')?.value || '';
        const status = document.getElementById('rentalStatusFilter')?.value || '';
        const url = `/api/rentals?keyword=${encodeURIComponent(keyword)}&status=${encodeURIComponent(status)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayRentals(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="12" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="12" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

function displayRentals(rentals) {
    const tbody = document.getElementById('rentalsTableBody');

    if (rentals.length === 0) {
        tbody.innerHTML = '<tr><td colspan="13" class="text-center">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = rentals.map(r => {
        const statusClass = r.status === '进行中' ? 'active' :
                          r.status === '已完成' ? 'completed' : '';

        const returnBtn = r.status === '进行中' ? `
            <button class="btn btn-sm btn-success" onclick="returnSelectedRental(${r.rental_id})">
                <i class="bi bi-check-circle"></i> 退租
            </button>
        ` : '';

        return `
            <tr onclick="selectRental(${r.rental_id})" data-rental="${r.rental_id}">
                <td><strong>#${r.rental_id}</strong></td>
                <td>${escapeHtml(r.plate_number)}</td>
                <td>${escapeHtml(r.customer_name || '')}</td>
                <td>${escapeHtml(r.driver_name || '无')}</td>
                <td><span class="badge bg-info">${escapeHtml(r.rental_mode)}</span></td>
                <td>¥${formatMoney(r.rental_rate)}/天</td>
                <td>${r.rental_period}天</td>
                <td>¥${formatMoney(r.deposit)}</td>
                <td>${formatDate(r.start_date)}</td>
                <td>${formatDate(r.return_date) || '-'}</td>
                <td>${r.actual_amount ? '¥' + formatMoney(r.actual_amount) : '-'}</td>
                <td><span class="status-badge ${statusClass}">${escapeHtml(r.status)}</span></td>
                <td>${returnBtn}</td>
            </tr>
        `;
    }).join('');
}

function selectRental(rentalId) {
    document.querySelectorAll('#rentalsTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });
    const row = document.querySelector(`tr[data-rental="${rentalId}"]`);
    if (row) {
        row.classList.add('selected');
        selectedRentalId = rentalId;
    }
}

function handleRentalSearch() {
    loadRentals();
}

function showAddRentalModal() {
    showToast('租车功能需要实现模态框', 'info');
}

async function returnSelectedRental(rentalId) {
    selectedRentalId = rentalId || selectedRentalId;
    if (!selectedRentalId) {
        showToast('请先选择要退租的记录！', 'error');
        return;
    }

    const returnDate = prompt('请输入退租日期（YYYY-MM-DD）：');
    if (!returnDate) return;

    const actualAmount = prompt('请输入实收金额：');
    if (!actualAmount) return;

    try {
        const response = await fetch(`/api/rentals/${selectedRentalId}/return`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                return_date: returnDate,
                actual_amount: parseFloat(actualAmount)
            })
        });

        const data = await response.json();

        if (data.success) {
            showToast('退租成功！', 'success');
            selectedRentalId = null;
            loadRentals();
            loadVehicles();
            if (document.getElementById('dashboard').classList.contains('active')) {
                loadDashboard();
            }
        } else {
            showToast(data.message || '退租失败！', 'error');
        }
    } catch (error) {
        showToast('网络错误，请稍后重试！', 'error');
    }
}

// ========== 客户管理 ==========
async function loadCustomers() {
    const tbody = document.getElementById('customersTableBody');
    tbody.innerHTML = '<tr><td colspan="6" class="loading">加载中...</td></tr>';

    try {
        const keyword = document.getElementById('customerSearchInput')?.value || '';
        const url = `/api/customers?keyword=${encodeURIComponent(keyword)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayCustomers(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="6" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="6" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

function displayCustomers(customers) {
    const tbody = document.getElementById('customersTableBody');

    if (customers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = customers.map(c => `
        <tr onclick="selectCustomer('${c.id_card}')" data-customer="${c.id_card}">
            <td><strong>${escapeHtml(c.id_card)}</strong></td>
            <td>${escapeHtml(c.name)}</td>
            <td><span class="badge bg-info">${escapeHtml(c.gender)}</span></td>
            <td>${formatDate(c.birth_date)}</td>
            <td>${escapeHtml(c.address || '-')}</td>
            <td>${escapeHtml(c.phone || '-')}</td>
        </tr>
    `).join('');
}

function selectCustomer(idCard) {
    document.querySelectorAll('#customersTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });
    const row = document.querySelector(`tr[data-customer="${idCard}"]`);
    if (row) {
        row.classList.add('selected');
        selectedCustomerId = idCard;
    }
}

function handleCustomerSearch() {
    loadCustomers();
}

function showAddCustomerModal() {
    showToast('添加客户功能需要实现模态框', 'info');
}

// ========== 司机管理 ==========
async function loadDrivers() {
    const tbody = document.getElementById('driversTableBody');
    tbody.innerHTML = '<tr><td colspan="7" class="loading">加载中...</td></tr>';

    try {
        const keyword = document.getElementById('driverSearchInput')?.value || '';
        const url = `/api/drivers?keyword=${encodeURIComponent(keyword)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            displayDrivers(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="7" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

function displayDrivers(drivers) {
    const tbody = document.getElementById('driversTableBody');

    if (drivers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center">暂无数据</td></tr>';
        return;
    }

    tbody.innerHTML = drivers.map(d => `
        <tr onclick="selectDriver('${d.id_card}')" data-driver="${d.id_card}">
            <td><strong>${escapeHtml(d.id_card)}</strong></td>
            <td>${escapeHtml(d.name)}</td>
            <td><span class="badge bg-info">${escapeHtml(d.gender)}</span></td>
            <td>${formatDate(d.birth_date)}</td>
            <td>${escapeHtml(d.address || '-')}</td>
            <td>${escapeHtml(d.phone || '-')}</td>
            <td><code>${escapeHtml(d.license_number)}</code></td>
        </tr>
    `).join('');
}

function selectDriver(idCard) {
    document.querySelectorAll('#driversTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });
    const row = document.querySelector(`tr[data-driver="${idCard}"]`);
    if (row) {
        row.classList.add('selected');
        selectedDriverId = idCard;
    }
}

function handleDriverSearch() {
    loadDrivers();
}

function showAddDriverModal() {
    showToast('添加司机功能需要实现模态框', 'info');
}

// ========== 报表统计 ==========
async function loadReports() {
    try {
        // 加载租赁统计
        const statsResponse = await fetch('/api/reports/rental-statistics');
        const statsData = await statsResponse.json();

        if (statsData.success) {
            document.getElementById('totalRentals').textContent = statsData.data.total_rentals || 0;
            document.getElementById('totalRevenue').textContent = '¥' + formatMoney(statsData.data.total_revenue || 0);
            document.getElementById('averageRevenue').textContent = '¥' + formatMoney(statsData.data.average_revenue || 0);
        }

        // 加载车辆状况汇总
        const statusResponse = await fetch('/api/reports/vehicle-status');
        const statusData = await statusResponse.json();

        if (statusData.success) {
            const tbody = document.getElementById('vehicleStatusTableBody');
            const statuses = statusData.data;

            if (Object.keys(statuses).length === 0) {
                tbody.innerHTML = '<tr><td colspan="2" class="text-center">暂无数据</td></tr>';
            } else {
                const statusClasses = {
                    '可用': 'available',
                    '已租': 'rented',
                    '维修中': 'maintenance',
                    '已报废': ''
                };

                tbody.innerHTML = Object.entries(statuses).map(([status, count]) => {
                    const statusClass = statusClasses[status] || '';
                    return `
                        <tr>
                            <td><span class="status-badge ${statusClass}">${escapeHtml(status)}</span></td>
                            <td><strong>${count}</strong> 辆</td>
                        </tr>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        showToast('加载报表失败', 'error');
    }
}

// ========== 用户管理 ==========
async function loadUsers() {
    const tbody = document.getElementById('usersTableBody');
    tbody.innerHTML = '<tr><td colspan="5" class="loading">加载中...</td></tr>'; // 修正列数为5

    try {
        const response = await fetch('/api/users');
        const data = await response.json();

        if (data.success) {
            displayUsers(data.data);
        } else {
            tbody.innerHTML = `<tr><td colspan="5" class="loading">${data.message || '加载失败'}</td></tr>`;
        }
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

function displayUsers(users) {
    const tbody = document.getElementById('usersTableBody');

    if (users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center">暂无数据</td></tr>';
        return;
    }

    const typeColors = {
        '客户': 'bg-primary',
        '司机': 'bg-info',
        '管理员': 'bg-warning',
        '系统管理员': 'bg-danger'
    };

    tbody.innerHTML = users.map(u => `
        <tr onclick="selectUser(${u.user_id})" data-user="${u.user_id}">
            <td><strong>#${u.user_id}</strong></td>
            <td>${escapeHtml(u.username)}</td>
            <td><span class="badge ${typeColors[u.user_type] || 'bg-secondary'}">${escapeHtml(u.user_type)}</span></td>
            <td>${formatDate(u.created_at)}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick="editSelectedUser(${u.user_id})">
                    <i class="bi bi-pencil"></i>
                </button>
                ${u.user_type !== '系统管理员' ? `
                <button class="btn btn-sm btn-danger" onclick="deleteSelectedUser(${u.user_id})">
                    <i class="bi bi-trash"></i>
                </button>
                ` : ''}
            </td>
        </tr>
    `).join('');
}

function selectUser(userId) {
    document.querySelectorAll('#usersTableBody tr').forEach(tr => {
        tr.classList.remove('selected');
    });
    const row = document.querySelector(`tr[data-user="${userId}"]`);
    if (row) {
        row.classList.add('selected');
        selectedUserId = userId;
    }
}

function showAddUserModal() {
    showToast('添加用户功能需要实现模态框', 'info');
}

function editSelectedUser(userId) {
    selectedUserId = userId || selectedUserId;
    if (!selectedUserId) {
        showToast('请先选择要修改的用户！', 'error');
        return;
    }

    // 新增编辑用户模态框（与添加用户模态框结构一致）
    const modalHtml = `
    <div id="editUserModal" class="modal" style="display: block;">
        <div class="modal-overlay" onclick="closeEditUserModal()"></div>
        <div class="modal-content">
            <div class="modal-header">
                <h2>编辑用户</h2>
                <span class="modal-close" onclick="closeEditUserModal()">&times;</span>
            </div>
            <div class="modal-body">
                <form id="editUserForm">
                    <input type="hidden" id="editUserId" value="${selectedUserId}">
                    <div class="form-group">
                        <label for="editUsername">用户名</label>
                        <input type="text" id="editUsername" name="username" required>
                    </div>
                    <div class="form-group">
                        <label for="editPassword">密码（不修改请留空）</label>
                        <input type="password" id="editPassword" name="password" minlength="6">
                    </div>
                    <div class="form-group">
                        <label for="editUserType">用户类型</label>
                        <select id="editUserType" name="user_type" required>
                            <option value="管理员">管理员</option>
                            <option value="系统管理员">系统管理员</option>
                        </select>
                    </div>
                </form>
            </div>
            <div class="modal-footer">
                <button class="btn btn-default" onclick="closeEditUserModal()">取消</button>
                <button class="btn btn-success" onclick="submitEditUser()">确定修改</button>
            </div>
        </div>
    </div>`;

    // 添加到页面
    document.body.insertAdjacentHTML('beforeend', modalHtml);

    // 加载用户当前信息
    fetch(`/api/users/${selectedUserId}`)
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                document.getElementById('editUsername').value = data.data.username;
                document.getElementById('editUserType').value = data.data.user_type;
            }
        });
}

function deleteSelectedUser(userId) {
    selectedUserId = userId || selectedUserId;
    if (!selectedUserId) {
        showToast('请先选择要删除的用户！', 'error');
        return;
    }
    if (!confirm(`确定要删除用户ID为 "${selectedUserId}" 的用户吗？`)) {
        return;
    }

    fetch(`/api/users/${selectedUserId}`, {
        method: 'DELETE'
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast('删除成功！', 'success');
            loadUsers();
        } else {
            showToast(data.message || '删除失败！', 'error');
        }
    })
    .catch(error => {
        showToast('网络错误，请稍后重试！', 'error');
    });
}
// 显示添加用户模态框
function showAddUserModal() {
    // 重置表单
    document.getElementById('addUserForm').reset();
    // 显示模态框
    document.getElementById('addUserModal').style.display = 'block';
}

// 关闭添加用户模态框
function closeAddUserModal() {
    document.getElementById('addUserModal').style.display = 'none';
}

// 提交添加用户表单
function submitEditUser() {
    const userId = document.getElementById('editUserId').value;
    const username = document.getElementById('editUsername').value.trim();
    const password = document.getElementById('editPassword').value.trim();
    const userType = document.getElementById('editUserType').value;

    if (!username) {
        showToast('请输入用户名', 'error');
        return;
    }

    const data = { username, user_type: userType };
    if (password) data.password = password;

    fetch(`/api/users/${userId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast('修改成功！', 'success');
            closeEditUserModal();
            loadUsers();
        } else {
            showToast(data.message || '修改失败', 'error');
        }
    });
}

function closeEditUserModal() {
    const modal = document.getElementById('editUserModal');
    if (modal) modal.remove();
}
