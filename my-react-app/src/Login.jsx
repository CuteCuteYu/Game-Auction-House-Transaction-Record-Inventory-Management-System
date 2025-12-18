import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import './Login.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [errors, setErrors] = useState({});

  const validateForm = () => {
    const newErrors = {};

    if (!email) {
      newErrors.email = '邮箱不能为空';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      newErrors.email = '请输入有效的邮箱地址';
    }

    if (!password) {
      newErrors.password = '密码不能为空';
    } else if (password.length < 6) {
      newErrors.password = '密码至少需要6个字符';
    }

    return newErrors;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const validationErrors = validateForm();

    if (Object.keys(validationErrors).length === 0) {
      try {
        // 调用后端登录API
        const response = await fetch('http://localhost:3000/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, password }),
        });

        if (response.ok) {
          const data = await response.json();
          
          // 确保user对象存在
          if (data.user && data.user.username) {
            // 使用sessionStorage作为备选
            sessionStorage.setItem('username', data.user.username);
            // 同时使用URL参数传递用户名
            window.location.href = `http://localhost:8080?username=${encodeURIComponent(data.user.username)}`;
          } else {
            console.error('响应中没有user对象或用户名');
            alert('登录成功，但未获取到用户信息');
          }
        } else {
          const errorData = await response.json();
          alert(`登录失败: ${errorData.detail}`);
        }
      } catch (error) {
        console.error('登录错误:', error);
        alert('登录失败，请检查网络连接或稍后重试');
      }
    } else {
      setErrors(validationErrors);
    }
  };



  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1 className="login-title">欢迎回来</h1>
          <p className="login-subtitle">请登录您的账户</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label htmlFor="email" className="form-label">
              邮箱地址
            </label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={`form-input ${errors.email ? 'error' : ''}`}
              placeholder="请输入您的邮箱"
            />
            {errors.email && <span className="error-message">{errors.email}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="password" className="form-label">
              密码
            </label>
            <input
              type="password"
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={`form-input ${errors.password ? 'error' : ''}`}
              placeholder="请输入您的密码"
            />
            {errors.password && <span className="error-message">{errors.password}</span>}
          </div>

          <div className="form-options">
            <div className="remember-me">
              <input
                type="checkbox"
                id="remember"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
              />
              <label htmlFor="remember">记住我</label>
            </div>
            <a href="#" className="forgot-password">
              忘记密码？
            </a>
          </div>

          <button type="submit" className="login-button">
            登录
          </button>
        </form>



        <div className="signup-link">
          还没有账户？ <Link to="/register">立即注册</Link>
        </div>
      </div>
    </div>
  );
};

export default Login;