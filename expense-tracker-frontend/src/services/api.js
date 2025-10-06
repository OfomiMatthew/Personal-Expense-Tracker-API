import axios from 'axios';


const BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})


const setToken = (token)=>{
  localStorage.setItem('access_token',token)
  api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
}

const getToken = ()=>{
  return localStorage.getItem('access_token')
}

const removeToken = ()=>{
  localStorage.removeItem('access_token')
  delete api.defaults.headers.common['Authorization'];
}

const savedToken = getToken();

if(savedToken){
  api.defaults.headers.common['Authorization'] = `Bearer ${savedToken}`;
}

const register = async (userData)=>{
  const response = await api.post('/auth/register', userData);
  return response.data;
}

const login = async(credentials)=>{
const response = await api.post('/auth/login', credentials)
const {access_token} = response.data
setToken(access_token)
return response.data
}


const getCurrentUser = async()=>{
  const response = await api.get('/auth/me');
  return response.data;
}

const logout = ()=>{
  removeToken();
}

const getCategories = async ()=>{
  const response = await api.get('/categories');
  return response.data;
}


const createCategory = async (categoryData)=>{
  const response = await api.post('/categories', categoryData);
  return response.data;
}


const createDefaultCategories = async ()=>{
  const response = await api.post('/categories/create-defaults')
  return response.data;
}

const deleteCategory = async(categoryId)=>{
  const response = await api.delete(`/categories/${categoryId}`);
  return response.data;
}

const getExpenses = async(filters ={})=>{
  const params = new URLSearchParams()
  Object.keys(filters).forEach(key=>{
    if(filters[key] !==null && filters[key] !== undefined && filters[key]!==''){
      params.append(key,filters[key])
    }
     
  })

  const response = await api.get(`/expenses/?${params.toString()}`);
  return response.data;
}


const createExpense = async(expenseData)=>{
  const response = await api.post('/expenses', expenseData);
  return response.data;

}


const updateExpense = async(expenseId, expenseData)=>{
  const response = await api.put(`/expenses/${expenseId}`, expenseData);
  return response.data;
}

const deleteExpense = async(expenseId)=>{
  const response = await api.delete(`/expenses/${expenseId}`);
  return response.data;
}


const getExpenseSummary = async(filters={})=>{
  const params = new URLSearchParams()
  Object.keys(filters).forEach(key=>{
    if(filters[key]){
      params.append(key,filters[key])
    }
  })
  const response = await api.get(`/expenses/summary/stats?${params.toString()}`);
  return response.data;
}


api.interceptors.response.use(
  (response)=>{
    return response;
  },
  (error)=>{
    if(error.response?.status===401){
      removeToken();
      window.location.href = '/login';
    }
    return
  }
)

const apiService ={
  register,
  login,
  getCurrentUser,
  logout,
  getCategories,
  createCategory,
  createDefaultCategories,
  deleteCategory,
  getExpenses,
  createExpense,
  updateExpense,
  deleteExpense,
  getExpenseSummary,
  setToken,
  getToken,
  removeToken,

}

export default apiService;