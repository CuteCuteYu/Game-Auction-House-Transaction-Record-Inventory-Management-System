import React, { useState, useEffect } from 'react';
import './App.css';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import { Line } from 'react-chartjs-2';

// 注册Chart.js组件
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function App() {
  // 获取用户名
  const [username, setUsername] = useState('');
  // 当前激活的标签页
  const [activeTab, setActiveTab] = useState('inventory');
  
  // 进货表单状态
  const [purchaseForm, setPurchaseForm] = useState({
    item_name: '',
    price: '',
    quantity: '',
    purchase_time: new Date().toISOString().slice(0, 16)
  });
  
  // 销售表单状态
  const [saleForm, setSaleForm] = useState({
    sale_time: new Date().toISOString().slice(0, 16),
    item_name: '',
    quantity: '',
    price: ''
  });
  
  // 存货调整表单状态
  const [adjustmentForm, setAdjustmentForm] = useState({
    item_name: '',
    quantity: '',
    reason: '',
    adjustment_time: new Date().toISOString().slice(0, 16)
  });
  
  // 数据状态
  const [purchases, setPurchases] = useState([]);
  const [sales, setSales] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [adjustments, setAdjustments] = useState([]);
  const [profitAnalysis, setProfitAnalysis] = useState({});
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  
  // 从URL参数、sessionStorage或localStorage获取用户名
  useEffect(() => {
    // 函数：从多种来源获取用户名
    const getUsername = () => {
      let username = null;
      
      // 1. 检查URL参数（最可靠的新登录方式）
      try {
        const urlParams = new URLSearchParams(window.location.search);
        username = urlParams.get('username');
        console.log('从URL参数获取用户名:', username);
        if (username) {
          // 保存到localStorage和sessionStorage以持久化
          localStorage.setItem('username', username);
          sessionStorage.setItem('username', username);
          // 移除URL中的用户名参数以保持URL整洁
          window.history.replaceState({}, document.title, window.location.pathname);
          return username;
        }
      } catch (error) {
        console.error('解析URL参数失败:', error);
      }
      
      // 2. 检查sessionStorage
      username = sessionStorage.getItem('username');
      console.log('从sessionStorage获取用户名:', username);
      if (username) {
        return username;
      }
      
      // 3. 检查localStorage
      username = localStorage.getItem('username');
      console.log('从localStorage获取用户名:', username);
      if (username) {
        return username;
      }
      
      return null;
    };
    
    // 获取用户名并设置
    const username = getUsername();
    if (username) {
      setUsername(username);
      loadData(username);
    } else {
      console.error('无法从任何来源获取用户名');
    }
  }, []);
  
  // 加载所有数据
  const loadData = async (username) => {
    try {
      // 并行加载所有数据
      const [purchasesRes, salesRes, inventoryRes, adjustmentsRes, profitRes] = await Promise.all([
        fetch(`http://localhost:3001/purchases/${username}`),
        fetch(`http://localhost:3001/sales/${username}`),
        fetch(`http://localhost:3001/inventory/${username}`),
        fetch(`http://localhost:3001/inventory/adjustments/${username}`),
        fetch(`http://localhost:3001/profit-analysis/${username}`)
      ]);
      
      if (purchasesRes.ok) setPurchases(await purchasesRes.json());
      if (salesRes.ok) setSales(await salesRes.json());
      if (inventoryRes.ok) setInventory(await inventoryRes.json());
      if (adjustmentsRes.ok) setAdjustments(await adjustmentsRes.json());
      if (profitRes.ok) setProfitAnalysis(await profitRes.json());
    } catch (error) {
      console.error('加载数据失败:', error);
      alert('加载数据失败，请检查网络连接');
    }
  };
  
  // 导出报表
  const handleExportReport = async () => {
    try {
      const response = await fetch(`http://localhost:3001/export-report/${username}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        // 创建下载链接
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `inventory_report_${new Date().toISOString().slice(0, 10)}.html`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        alert('报表导出成功');
      } else {
        throw new Error('导出报表失败');
      }
    } catch (error) {
      console.error('导出报表失败:', error);
      alert('导出报表失败，请检查网络连接');
    }
  };
  
  // 清空数据
  const handleClearData = async () => {
    try {
      const response = await fetch(`http://localhost:3001/clear-data/${username}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        // 清空本地状态
        setPurchases([]);
        setSales([]);
        setInventory([]);
        setAdjustments([]);
        setProfitAnalysis({});
        setShowConfirmModal(false);
        alert('数据清空成功');
      } else {
        throw new Error('清空数据失败');
      }
    } catch (error) {
      console.error('清空数据失败:', error);
      alert('清空数据失败，请检查网络连接');
    }
  };
  
  // 处理进货表单提交
  const handlePurchaseSubmit = async (e) => {
    e.preventDefault();
    if (!username) return;
    
    try {
      const response = await fetch('http://localhost:3001/purchases', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...purchaseForm,
          username,
          price: parseFloat(purchaseForm.price),
          quantity: parseInt(purchaseForm.quantity)
        })
      });
      
      if (response.ok) {
        alert('进货记录添加成功');
        // 重置表单
        setPurchaseForm({
          item_name: '',
          price: '',
          quantity: '',
          purchase_time: new Date().toISOString().slice(0, 16)
        });
        // 重新加载数据
        loadData(username);
      } else {
        const errorData = await response.json();
        alert(`添加失败: ${errorData.detail}`);
      }
    } catch (error) {
      console.error('添加进货记录失败:', error);
      alert('添加进货记录失败，请检查网络连接');
    }
  };
  
  // 处理销售表单提交
  const handleSaleSubmit = async (e) => {
    e.preventDefault();
    if (!username) return;
    
    try {
      const response = await fetch('http://localhost:3001/sales', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...saleForm,
          username,
          customer: '', // 保持与后端API兼容，传递空字符串
          price: parseFloat(saleForm.price),
          quantity: parseInt(saleForm.quantity)
        })
      });
      
      if (response.ok) {
        alert('销售记录添加成功');
        // 重置表单
        setSaleForm({
          sale_time: new Date().toISOString().slice(0, 16),
          customer: '',
          item_name: '',
          quantity: '',
          price: ''
        });
        // 重新加载数据
        loadData(username);
      } else {
        const errorData = await response.json();
        alert(`添加失败: ${errorData.detail}`);
      }
    } catch (error) {
      console.error('添加销售记录失败:', error);
      alert('添加销售记录失败，请检查网络连接');
    }
  };
  
  // 处理存货调整表单提交
  const handleAdjustmentSubmit = async (e) => {
    e.preventDefault();
    if (!username) return;
    
    try {
      const response = await fetch('http://localhost:3001/inventory/adjust', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...adjustmentForm,
          username,
          quantity: parseInt(adjustmentForm.quantity)
        })
      });
      
      if (response.ok) {
        alert('存货调整成功');
        // 重置表单
        setAdjustmentForm({
          item_name: '',
          quantity: '',
          reason: '',
          adjustment_time: new Date().toISOString().slice(0, 16)
        });
        // 重新加载数据
        loadData(username);
      } else {
        const errorData = await response.json();
        alert(`调整失败: ${errorData.detail}`);
      }
    } catch (error) {
      console.error('调整存货失败:', error);
      alert('调整存货失败，请检查网络连接');
    }
  };
  
  return (
    <div className="dashboard">
      {/* 顶部导航栏 */}
      <header className="dashboard-header">
        <h1>游戏拍卖行交易记录进销存管理系统</h1>
        <div className="user-info">
          <span>欢迎，{username || '访客'}</span>
          <button 
            className="logout-btn"
            onClick={() => {
              localStorage.removeItem('username');
              window.location.href = 'http://localhost:80';
            }}
          >
            退出登录
          </button>
        </div>
      </header>
      
      {/* 主要内容区域 */}
      <main className="dashboard-main">
        {/* 标签页导航 */}
        <div className="tabs">
          <button 
            className={`tab-btn ${activeTab === 'purchase' ? 'active' : ''}`}
            onClick={() => setActiveTab('purchase')}
          >
            进货管理
          </button>
          <button 
            className={`tab-btn ${activeTab === 'sale' ? 'active' : ''}`}
            onClick={() => setActiveTab('sale')}
          >
            销售管理
          </button>
          <button 
            className={`tab-btn ${activeTab === 'inventory' ? 'active' : ''}`}
            onClick={() => setActiveTab('inventory')}
          >
            存货管理
          </button>
          <button 
            className={`tab-btn ${activeTab === 'analysis' ? 'active' : ''}`}
            onClick={() => setActiveTab('analysis')}
          >
            利润分析
          </button>
          <button 
            className={`tab-btn ${activeTab === 'report' ? 'active' : ''}`}
            onClick={() => setActiveTab('report')}
          >
            导出报表
          </button>
        </div>
        
        {/* 标签页内容 */}
        <div className="tab-content">
          {/* 进货管理 */}
          {activeTab === 'purchase' && (
            <div className="purchase-section">
              <h2>进货管理</h2>
              <form onSubmit={handlePurchaseSubmit} className="data-form">
                <div className="form-row">
                  <div className="form-group">
                    <label>货物名称</label>
                    <input 
                      type="text" 
                      value={purchaseForm.item_name} 
                      onChange={(e) => setPurchaseForm({...purchaseForm, item_name: e.target.value})}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>价格</label>
                    <input 
                      type="number" 
                      step="0.01"
                      value={purchaseForm.price} 
                      onChange={(e) => setPurchaseForm({...purchaseForm, price: e.target.value})}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>数量</label>
                    <input 
                      type="number" 
                      value={purchaseForm.quantity} 
                      onChange={(e) => setPurchaseForm({...purchaseForm, quantity: e.target.value})}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>时间</label>
                    <input 
                      type="datetime-local" 
                      value={purchaseForm.purchase_time} 
                      onChange={(e) => setPurchaseForm({...purchaseForm, purchase_time: e.target.value})}
                      required
                    />
                  </div>
                </div>
                <button type="submit" className="submit-btn">添加进货记录</button>
              </form>
              
              {/* 进货价格趋势图 */}
              <h3>进货价格趋势</h3>
              <div className="chart-container">
                {purchases.length > 1 && (
                  <Line 
                    data={{
                      datasets: [
                        ...Array.from(
                          // 按货物名称分组
                          new Map(purchases.map(item => [item.item_name, []])).keys(),
                          itemName => {
                            // 过滤当前货物的所有进货记录并按时间排序
                            const itemPurchases = purchases
                              .filter(p => p.item_name === itemName)
                              .sort((a, b) => new Date(a.purchase_time) - new Date(b.purchase_time));
                            
                            // 只显示有多次进货的货物
                            if (itemPurchases.length < 2) return null;
                            
                            return {
                              label: itemName,
                              data: itemPurchases.map(p => ({
                                x: p.purchase_time,
                                y: parseFloat(p.price)
                              })),
                              borderColor: `hsl(${(Math.random() * 360).toString(10)}, 70%, 60%)`,
                              backgroundColor: `hsl(${(Math.random() * 360).toString(10)}, 70%, 90%)`,
                              tension: 0.1,
                              fill: false
                            };
                          }
                        ).filter(dataset => dataset !== null)
                      ]
                    }}
                    options={{
                      responsive: true,
                      plugins: {
                        title: {
                          display: true,
                          text: '货物进货价格趋势' 
                        },
                        tooltip: {
                          mode: 'index',
                          intersect: false
                        },
                        legend: {
                          position: 'top'
                        }
                      },
                      scales: {
                        x: {
                          title: {
                            display: true,
                            text: '时间'
                          }
                        },
                        y: {
                          title: {
                            display: true,
                            text: '价格 (¥)'
                          }
                        }
                      }
                    }}
                  />
                )}
                {purchases.length <= 1 && (
                  <p className="no-data">进货记录不足，无法显示趋势图</p>
                )}
              </div>
              
              <h3>进货记录</h3>
              <div className="data-table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>时间</th>
                      <th>货物名称</th>
                      <th>价格</th>
                      <th>数量</th>
                    </tr>
                  </thead>
                  <tbody>
                    {purchases.map((purchase, index) => (
                      <tr key={index}>
                        <td>{purchase.purchase_time}</td>
                        <td>{purchase.item_name}</td>
                        <td>¥{parseFloat(purchase.price).toFixed(2)}</td>
                        <td>{purchase.quantity}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          
          {/* 销售管理 */}
          {activeTab === 'sale' && (
            <div className="sale-section">
              <h2>销售管理</h2>
              <form onSubmit={handleSaleSubmit} className="data-form">
                <div className="form-row">
                  <div className="form-group">
                    <label>销售时间</label>
                    <input 
                      type="datetime-local" 
                      value={saleForm.sale_time} 
                      onChange={(e) => setSaleForm({...saleForm, sale_time: e.target.value})}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>货物名称</label>
                    <select 
                      value={saleForm.item_name} 
                      onChange={(e) => setSaleForm({...saleForm, item_name: e.target.value})}
                      required
                    >
                      <option value="">请选择货物</option>
                      {inventory.map((item, index) => (
                        <option key={index} value={item.item_name}>
                          {item.item_name}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
                <div className="form-row">
                  <div className="form-group">
                    <label>销售数量</label>
                    <input 
                      type="number" 
                      value={saleForm.quantity} 
                      onChange={(e) => setSaleForm({...saleForm, quantity: e.target.value})}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>销售价格</label>
                    <input 
                      type="number" 
                      step="0.01"
                      value={saleForm.price} 
                      onChange={(e) => setSaleForm({...saleForm, price: e.target.value})}
                      required
                    />
                  </div>
                </div>
                <button type="submit" className="submit-btn">添加销售记录</button>
              </form>
              
              {/* 销售价格趋势图 */}
              <h3>销售价格趋势</h3>
              <div className="chart-container">
                {sales.length > 1 && (
                  <Line 
                    data={{
                      datasets: [
                        ...Array.from(
                          // 按货物名称分组
                          new Map(sales.map(item => [item.item_name, []])).keys(),
                          itemName => {
                            // 过滤当前货物的所有销售记录并按时间排序
                            const itemSales = sales
                              .filter(s => s.item_name === itemName)
                              .sort((a, b) => new Date(a.sale_time) - new Date(b.sale_time));
                            
                            // 只显示有多次销售的货物
                            if (itemSales.length < 2) return null;
                            
                            return {
                              label: itemName,
                              data: itemSales.map(s => ({
                                x: s.sale_time,
                                y: parseFloat(s.price)
                              })),
                              borderColor: `hsl(${(Math.random() * 360).toString(10)}, 70%, 60%)`,
                              backgroundColor: `hsl(${(Math.random() * 360).toString(10)}, 70%, 90%)`,
                              tension: 0.1,
                              fill: false
                            };
                          }
                        ).filter(dataset => dataset !== null)
                      ]
                    }}
                    options={{
                      responsive: true,
                      plugins: {
                        title: {
                          display: true,
                          text: '货物销售价格趋势' 
                        },
                        tooltip: {
                          mode: 'index',
                          intersect: false
                        },
                        legend: {
                          position: 'top'
                        }
                      },
                      scales: {
                        x: {
                          title: {
                            display: true,
                            text: '时间'
                          }
                        },
                        y: {
                          title: {
                            display: true,
                            text: '销售价格 (¥)'
                          }
                        }
                      }
                    }}
                  />
                )}
                {sales.length <= 1 && (
                  <p className="no-data">销售记录不足，无法显示趋势图</p>
                )}
              </div>
              
              <h3>销售记录</h3>
              <div className="data-table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>时间</th>
                      <th>货物名称</th>
                      <th>数量</th>
                      <th>价格</th>
                      <th>利润</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sales.map((sale, index) => (
                      <tr key={index}>
                        <td>{sale.sale_time}</td>
                        <td>{sale.item_name}</td>
                        <td>{sale.quantity}</td>
                        <td>¥{parseFloat(sale.price).toFixed(2)}</td>
                        <td>¥{parseFloat(sale.profit).toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          
          {/* 存货管理 */}
          {activeTab === 'inventory' && (
            <div className="inventory-section">
              <h2>存货管理</h2>
              <h3>当前存货</h3>
              <div className="data-table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>货物名称</th>
                      <th>数量</th>
                      <th>成本价格</th>
                    </tr>
                  </thead>
                  <tbody>
                    {inventory.map((item, index) => (
                      <tr key={index}>
                        <td>{item.item_name}</td>
                        <td>{item.quantity}</td>
                        <td>¥{parseFloat(item.price).toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              
              <h3>手动调整存货</h3>
              <form onSubmit={handleAdjustmentSubmit} className="data-form">
                <div className="form-row">
                  <div className="form-group">
                    <label>货物名称</label>
                    <select 
                      value={adjustmentForm.item_name} 
                      onChange={(e) => setAdjustmentForm({...adjustmentForm, item_name: e.target.value})}
                      required
                    >
                      <option value="">请选择货物</option>
                      {inventory.map((item, index) => (
                        <option key={index} value={item.item_name}>
                          {item.item_name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="form-group">
                    <label>调整数量</label>
                    <input 
                      type="number" 
                      value={adjustmentForm.quantity} 
                      onChange={(e) => setAdjustmentForm({...adjustmentForm, quantity: e.target.value})}
                      required
                    />
                    <small>正数增加，负数减少</small>
                  </div>
                </div>
                <div className="form-row">
                  <div className="form-group full-width">
                    <label>调整原因</label>
                    <input 
                      type="text" 
                      value={adjustmentForm.reason} 
                      onChange={(e) => setAdjustmentForm({...adjustmentForm, reason: e.target.value})}
                      required
                    />
                  </div>
                </div>
                <div className="form-row">
                  <div className="form-group">
                    <label>调整时间</label>
                    <input 
                      type="datetime-local" 
                      value={adjustmentForm.adjustment_time} 
                      onChange={(e) => setAdjustmentForm({...adjustmentForm, adjustment_time: e.target.value})}
                      required
                    />
                  </div>
                </div>
                <button type="submit" className="submit-btn">调整存货</button>
              </form>
              
              <h3>调整记录</h3>
              <div className="data-table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>时间</th>
                      <th>货物名称</th>
                      <th>调整数量</th>
                      <th>原因</th>
                    </tr>
                  </thead>
                  <tbody>
                    {adjustments.map((adjustment, index) => (
                      <tr key={index}>
                        <td>{adjustment.adjustment_time}</td>
                        <td>{adjustment.item_name}</td>
                        <td>{adjustment.quantity}</td>
                        <td>{adjustment.reason}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          
          {/* 利润分析 */}
          {activeTab === 'analysis' && (
            <div className="analysis-section">
              <h2>利润分析</h2>
              <div className="analysis-cards">
                <div className="analysis-card">
                  <h3>总收入</h3>
                  <p className="amount">¥{profitAnalysis.total_revenue?.toFixed(2) || '0.00'}</p>
                </div>
                <div className="analysis-card">
                  <h3>总成本</h3>
                  <p className="amount">¥{profitAnalysis.total_cost?.toFixed(2) || '0.00'}</p>
                </div>
                <div className="analysis-card">
                  <h3>总利润</h3>
                  <p className="amount profit">¥{profitAnalysis.total_profit?.toFixed(2) || '0.00'}</p>
                </div>
                <div className="analysis-card">
                  <h3>销售笔数</h3>
                  <p className="amount">{profitAnalysis.sales_count || 0}</p>
                </div>
              </div>
              
              <h3>按商品利润分析</h3>
              <div className="item-profit">
                {sales.length > 0 ? (
                  Object.entries(profitAnalysis.item_profit || {}).map(([itemName, totalProfit]) => {
                    // 计算当前商品的详细利润数据
                    const itemSales = sales.filter(sale => sale.item_name === itemName);
                    const saleCount = itemSales.length;
                    const totalRevenue = itemSales.reduce((sum, sale) => sum + parseFloat(sale.revenue), 0);
                    const totalCost = itemSales.reduce((sum, sale) => sum + parseFloat(sale.cost), 0);
                    const averageProfitPerItem = saleCount > 0 ? totalProfit / saleCount : 0;
                    
                    // 计算时间范围
                    if (itemSales.length > 0) {
                      const saleDates = itemSales.map(sale => new Date(sale.sale_time));
                      const earliestDate = new Date(Math.min(...saleDates));
                      const latestDate = new Date(Math.max(...saleDates));
                      const daysBetween = Math.ceil((latestDate - earliestDate) / (1000 * 60 * 60 * 24)) + 1;
                      const averageProfitPerDay = totalProfit / daysBetween;
                      
                      return (
                        <div key={itemName} className="profit-item detailed">
                          <div className="profit-item-header">
                            <span className="item-name">{itemName}</span>
                            <span className="item-profit-value">总利润: ¥{totalProfit.toFixed(2)}</span>
                          </div>
                          <div className="profit-item-details">
                            <div className="profit-detail">
                              <span className="detail-label">销售笔数:</span>
                              <span className="detail-value">{saleCount}</span>
                            </div>
                            <div className="profit-detail">
                              <span className="detail-label">总收入:</span>
                              <span className="detail-value">¥{totalRevenue.toFixed(2)}</span>
                            </div>
                            <div className="profit-detail">
                              <span className="detail-label">总成本:</span>
                              <span className="detail-value">¥{totalCost.toFixed(2)}</span>
                            </div>
                            <div className="profit-detail">
                              <span className="detail-label">平均每笔利润:</span>
                              <span className="detail-value">¥{averageProfitPerItem.toFixed(2)}</span>
                            </div>
                            <div className="profit-detail">
                              <span className="detail-label">平均每天利润:</span>
                              <span className="detail-value">¥{averageProfitPerDay.toFixed(2)}</span>
                            </div>
                          </div>
                        </div>
                      );
                    }
                    return null;
                  }).filter(Boolean)
                ) : (
                  <p className="no-data">暂无销售数据</p>
                )}
              </div>
            </div>
          )}
          
          {/* 导出报表 */}
          {activeTab === 'report' && (
            <div className="report-section">
              <h2>导出报表</h2>
              <div className="report-actions">
                <button 
                  className="submit-btn report-btn"
                  onClick={handleExportReport}
                >
                  导出报表
                </button>
                <button 
                  className="submit-btn clear-btn"
                  onClick={() => setShowConfirmModal(true)}
                >
                  清空数据
                </button>
              </div>
              
              {/* 清空数据确认模态框 */}
              {showConfirmModal && (
                <div className="modal-overlay">
                  <div className="modal-content">
                    <h3>确认清空数据</h3>
                    <p>提醒：请优先导出报表之后再清空数据，否则数据将无法恢复。</p>
                    <div className="modal-actions">
                      <button 
                        className="submit-btn cancel-btn"
                        onClick={() => setShowConfirmModal(false)}
                      >
                        取消
                      </button>
                      <button 
                        className="submit-btn confirm-btn"
                        onClick={handleClearData}
                      >
                        确认清空
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
