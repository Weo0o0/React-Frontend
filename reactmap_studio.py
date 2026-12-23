#!/usr/bin/env python3
"""
ReactMap Studio v2.0 (통합 시각화 학습 스튜디오)
비전공자·파이썬 입문자용 React · JavaScript 시각화 학습 도구 (표준 라이브러리 전용)

실행 방법:
  python reactmap_studio.py
  python reactmap_studio.py --react ./book-web --fastapi ./book-api --port 8765
"""

import argparse
import html
import json
import os
import re
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ==============================================================================
# 1. 커리큘럼 프리셋 (S1 ~ S8 코드 붙여넣기 해부실용)
# ==============================================================================
CODE_PRESETS: List[Dict[str, str]] = [
    {
        "id": "s1-p4-http-json",
        "label": "S1-P4 · HTTP & JSON 응답 읽기",
        "filename": "s1_p4_console.js",
        "desc": "JSON.stringify에서 undefined가 빠지는 원리와 fetch로 FastAPI 도서 목록을 읽는 실습",
        "code": """// 1) JS 객체 -> JSON 문자열 변환 (undefined는 직렬화에서 제외)
const book = {
  title: '파이썬 입문',
  price: 18000,
  isbn: undefined,
  author: { id: 1, name: '홍길동' }
};
const text = JSON.stringify(book);
const parsed = JSON.parse(text);
console.log(parsed.author.name);

// 2) FastAPI 백엔드 도서 목록 조회 (limit=3)
const response = await fetch('/books?limit=3');
const page = await response.json();
console.log(page.total, page.items.length);
console.table(
  page.items.map((b) => ({
    id: b.id,
    title: b.title,
    author: b.author.name,
    price: b.price
  }))
);""",
    },
    {
        "id": "s2-modern-js",
        "label": "S2 · 모던 JS (구조 분해 · map · filter)",
        "filename": "s2_modern_js.js",
        "desc": "React 코드의 80%를 차지하는 구조 분해, 화살표 함수, filter/map, 스프레드 문법",
        "code": """const books = [
  { id: 1, title: '리액트 첫걸음', price: 22000, available: true },
  { id: 2, title: 'FastAPI 실전', price: 28000, available: false },
  { id: 3, title: '보안 관제 입문', price: 25000, available: true }
];

// 조건에 맞는 책만 걸러내기 (filter) + 제목만 뽑기 (map)
const availableTitles = books
  .filter((b) => b.available === true)
  .map(({ title, price }) => `${title} (${price}원)`);

// 기존 배열을 건드리지 않고 새 책 추가 (스프레드 연산자 ...)
const newBook = { id: 4, title: '네트워크 기초', price: 20000, available: true };
const updatedBooks = [...books, newBook];

// 안전한 기본값 처리 (널 병합 ??)
const firstMemo = books[0]?.memo ?? '메모 없음';
console.log(availableTitles, updatedBooks.length, firstMemo);""",
    },
    {
        "id": "s3-react-usestate",
        "label": "S3 · React 컴포넌트 & useState 기초",
        "filename": "BookCounter.jsx",
        "desc": "데이터(state)만 바꾸면 React가 화면(DOM)을 자동 갱신하는 선언적 UI 구조",
        "code": """import { useState } from 'react';

export default function BookCounter({ initialBooks = [] }) {
  const [books, setBooks] = useState(initialBooks);
  const [title, setTitle] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    const nextBook = { id: Date.now(), title: title.trim() };
    setBooks([...books, nextBook]);
    setTitle('');
  };

  return (
    <section className="book-box">
      <h2>등록된 도서 ({books.length}권)</h2>
      <form onSubmit={handleSubmit}>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="도서 제목 입력"
        />
        <button type="submit">추가</button>
      </form>
      {books.length === 0 ? (
        <p>등록된 도서가 없습니다.</p>
      ) : (
        <ul>
          {books.map((book) => (
            <li key={book.id}>{book.title}</li>
          ))}
        </ul>
      )}
    </section>
  );
}""",
    },
    {
        "id": "s5-fastapi-sync",
        "label": "S5 · useEffect + FastAPI 조회·삭제(204)",
        "filename": "BookListPage.jsx",
        "desc": "화면 열릴 때 FastAPI에서 도서 목록을 가져오고, 삭제 시 204 No Content를 안전하게 처리",
        "code": """import { useEffect, useState } from 'react';

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export default function BookListPage() {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadBooks() {
      try {
        const res = await fetch(`${API_BASE}/books?limit=20`);
        if (!res.ok) throw new Error(`조회 실패 (${res.status})`);
        const data = await res.json();
        setBooks(data.items ?? []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    loadBooks();
  }, []);

  const handleDelete = async (bookId) => {
    const res = await fetch(`${API_BASE}/books/${bookId}`, { method: 'DELETE' });
    if (res.status === 204) {
      setBooks((prev) => prev.filter((b) => b.id !== bookId));
    }
  };

  if (loading) return <p>불러오는 중...</p>;
  if (error) return <p role="alert">{error}</p>;

  return (
    <main>
      {books.map((b) => (
        <div key={b.id}>
          <span>{b.title}</span>
          <button onClick={() => handleDelete(b.id)}>삭제</button>
        </div>
      ))}
    </main>
  );
}""",
    },
    {
        "id": "s8-auth-soc-audit",
        "label": "S8 · 로그인 & 보안(SOC) 점검 연습",
        "filename": "AuthAuditSample.jsx",
        "desc": "로그인 폼(x-www-form-urlencoded)과 의도적으로 심어둔 보안·React 위험 패턴 점검 체험",
        "code": """import { useEffect, useState } from 'react';

export default function AuthAuditSample({ rawAlertHtml }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [logs, setLogs] = useState([]);

  // [주의 연습] 의존성 배열([])이 빠진 useEffect
  useEffect(() => {
    fetch('http://127.0.0.1:8000/alerts')
      .then((res) => res.json())
      .then((data) => setLogs(data.items));
  });

  const handleLogin = async (e) => {
    e.preventDefault();
    const form = new URLSearchParams({ username: email, password });
    const res = await fetch('/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form
    });
    const data = await res.json();
    // [보안 점검 대상] localStorage에 JWT 토큰 보관
    localStorage.setItem('access_token', data.access_token);
  };

  return (
    <div>
      <form onSubmit={handleLogin}>
        <input value={email} onChange={(e) => setEmail(e.target.value)} />
        <button type="submit">로그인</button>
      </form>
      {/* [보안 점검 대상] 외부 문자열을 HTML로 직접 삽입 */}
      <div dangerouslySetInnerHTML={{ __html: rawAlertHtml }} />
      <ul>
        {logs.map((log) => (
          <li>{log.message}</li>
        ))}
      </ul>
    </div>
  );
}""",
    },
]


# ==============================================================================
# 2. 샘플 도서관리 + FastAPI 데모 프로젝트 (폴더 연결 전 즉시 체험용)
# ==============================================================================
DEMO_REACT_FILES: Dict[str, str] = {
    "src/main.jsx": """import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);""",
    "src/App.jsx": """import { useState } from 'react';
import BookListPage from './pages/BookListPage';
import LoginPage from './pages/LoginPage';
import AlertPanel from './components/AlertPanel';

export default function App() {
  const [tab, setTab] = useState('books');
  const [user, setUser] = useState(null);

  return (
    <div className="app-shell">
      <header>
        <button onClick={() => setTab('books')}>도서 목록</button>
        <button onClick={() => setTab('alerts')}>관제 대시보드</button>
        <button onClick={() => setTab('login')}>로그인</button>
      </header>
      {tab === 'books' && <BookListPage user={user} />}
      {tab === 'alerts' && <AlertPanel />}
      {tab === 'login' && <LoginPage onLoginSuccess={setUser} />}
    </div>
  );
}""",
    "src/pages/BookListPage.jsx": """import { useEffect, useState } from 'react';
import { fetchBooks, createBook, deleteBook } from '../api/books';
import BookCard from '../components/BookCard';
import BookForm from '../components/BookForm';

export default function BookListPage({ user }) {
  const [books, setBooks] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const page = await fetchBooks(20);
      setBooks(page.items ?? []);
      setTotal(page.total ?? 0);
      setLoading(false);
    }
    load();
  }, []);

  const handleAdd = async (payload) => {
    const created = await createBook(payload);
    setBooks((prev) => [created, ...prev]);
    setTotal((prev) => prev + 1);
  };

  const handleDelete = async (bookId) => {
    await deleteBook(bookId);
    setBooks((prev) => prev.filter((b) => b.id !== bookId));
    setTotal((prev) => prev - 1);
  };

  if (loading) return <p>도서 목록을 불러오는 중...</p>;

  return (
    <main>
      <h1>도서 관리 ({total}권)</h1>
      {user && <BookForm onSubmit={handleAdd} />}
      <div className="grid">
        {books.map((book) => (
          <BookCard key={book.id} book={book} onDelete={handleDelete} />
        ))}
      </div>
    </main>
  );
}""",
    "src/pages/LoginPage.jsx": """import { useState } from 'react';
import { loginWithForm } from '../api/auth';

export default function LoginPage({ onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const data = await loginWithForm(username, password);
      // 학습용 데모: 보안 진단 패널에서 토큰 저장 경고를 확인해 보세요
      localStorage.setItem('access_token', data.access_token);
      onLoginSuccess({ email: username });
    } catch (err) {
      setError('이메일 또는 비밀번호를 확인해 주세요.');
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <h2>운영자 로그인</h2>
      <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="이메일" />
      <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="비밀번호" />
      {error && <p className="err">{error}</p>}
      <button type="submit">로그인</button>
    </form>
  );
}""",
    "src/components/BookCard.jsx": """export default function BookCard({ book, onDelete }) {
  const authorName = book.author?.name ?? '저자 미상';
  return (
    <article className="card">
      <h3>{book.title}</h3>
      <p>저자: {authorName}</p>
      <p>가격: {book.price.toLocaleString()}원</p>
      <button onClick={() => onDelete(book.id)}>삭제</button>
    </article>
  );
}""",
    "src/components/BookForm.jsx": """import { useState } from 'react';

export default function BookForm({ onSubmit }) {
  const [title, setTitle] = useState('');
  const [price, setPrice] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    onSubmit({ title: title.trim(), price: Number(price) || 0 });
    setTitle('');
    setPrice('');
  };

  return (
    <form onSubmit={handleSubmit}>
      <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="책 제목" />
      <input value={price} onChange={(e) => setPrice(e.target.value)} placeholder="가격" />
      <button type="submit">도서 등록</button>
    </form>
  );
}""",
    "src/components/AlertPanel.jsx": """import { useEffect, useState } from 'react';
import { fetchAlerts } from '../api/alerts';

export default function AlertPanel() {
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    fetchAlerts().then((data) => setAlerts(data.items ?? []));
  }, []);

  return (
    <section>
      <h2>실시간 관제 경보 ({alerts.length})</h2>
      <ul>
        {alerts.map((a) => (
          <li key={a.id}>
            <strong>{a.severity}</strong> {a.signature} ({a.src_ip})
          </li>
        ))}
      </ul>
    </section>
  );
}""",
    "src/api/client.js": """const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export async function apiFetch(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers ?? {})
    },
    ...options
  });
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  if (response.status === 204) {
    return null;
  }
  return response.json();
}""",
    "src/api/books.js": """import { apiFetch } from './client';

export function fetchBooks(limit = 20) {
  return apiFetch(`/books?limit=${limit}`);
}

export function createBook(payload) {
  return apiFetch('/books', {
    method: 'POST',
    body: JSON.stringify(payload)
  });
}

export function deleteBook(bookId) {
  return apiFetch(`/books/${bookId}`, {
    method: 'DELETE'
  });
}""",
    "src/api/auth.js": """const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export async function loginWithForm(username, password) {
  const body = new URLSearchParams({ username, password });
  const response = await fetch(`${API_BASE}/auth/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body
  });
  if (!response.ok) throw new Error(`로그인 실패 (${response.status})`);
  return response.json();
}""",
    "src/api/alerts.js": """import { apiFetch } from './client';

export function fetchAlerts() {
  return apiFetch('/alerts');
}""",
}

DEMO_FASTAPI_FILES: Dict[str, str] = {
    "app/routers/books.py": """from fastapi import APIRouter, status

router = APIRouter(prefix="/books", tags=["books"])

@router.get("")
def list_books(limit: int = 20):
    return {"total": 0, "items": []}

@router.post("", status_code=status.HTTP_201_CREATED)
def create_book():
    return {"id": 1}

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int):
    return None
""",
    "app/routers/auth.py": """from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/token")
def issue_token():
    return {"access_token": "example", "token_type": "bearer"}
""",
    "app/routers/alerts.py": """from fastapi import APIRouter

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.get("")
def list_alerts():
    return {"items": []}
""",
}


# ==============================================================================
# 3. JS / React 단어 사전 & 파이썬 비교표
# ==============================================================================
VOCAB_RULES: List[Dict[str, Any]] = [
    {
        "token": "const / let",
        "regex": r"\b(const|let)\s+",
        "category": "JS 기초",
        "plain": "변수 선언 키워드예요. const는 재할당 불가(기본 권장), let은 값 변경이 필요할 때 써요.",
        "analogy": "const는 네임펜으로 적은 상자 이름표, let은 지우개 달린 연필 이름표",
        "python": "파이썬은 키워드 없이 `x = 1` (상수 강제 없음)",
    },
    {
        "token": "=> (화살표 함수)",
        "regex": r"=>",
        "category": "JS 기초",
        "plain": "함수를 짧게 적는 ES6 문법이에요. `(재료) => 결과` 형태로 읽어요.",
        "analogy": "길게 쓰는 요리책 대신 한 줄짜리 요약 레시피 메모",
        "python": "`lambda b: b['title']`",
    },
    {
        "token": "async / await",
        "regex": r"\b(async|await)\b",
        "category": "HTTP/API",
        "plain": "서버 응답처럼 시간이 걸리는 비동기 작업이 끝날 때까지 잠시 기다렸다가 결과를 받아요.",
        "analogy": "카페 진동벨을 받아 두고 울릴 때까지 잠깐 대기하기",
        "python": "파이썬 `async def` / `await`와 동일한 개념",
    },
    {
        "token": "fetch()",
        "regex": r"\bfetch\s*\(",
        "category": "HTTP/API",
        "plain": "브라우저에서 페이지 새로고침 없이 백엔드 API로 HTTP 요청을 보내는 내장 함수예요.",
        "analogy": "화면을 그대로 둔 채 주방(FastAPI)에 택배 주문 넣기",
        "python": "`requests.get(url)` 또는 `httpx.AsyncClient`",
    },
    {
        "token": "response.json()",
        "regex": r"\.json\s*\(\s*\)",
        "category": "HTTP/API",
        "plain": "HTTP 응답 본문(JSON 문자열)을 읽어 바로 쓸 수 있는 JS 객체·배열로 바꿔요.",
        "analogy": "도착한 택배 상자를 뜯어 내용물을 책상에 꺼내기",
        "python": "`response.json()`과 동일 (단, JS는 `await` 필수)",
    },
    {
        "token": "JSON.stringify / parse",
        "regex": r"\bJSON\.(stringify|parse)\b",
        "category": "HTTP/API",
        "plain": "stringify는 JS 값→JSON 문자열(직렬화), parse는 JSON 문자열→JS 값(역직렬화) 변환이에요.",
        "analogy": "가구를 납작하게 분해해 포장(stringify) ↔ 뜯어서 다시 조립(parse)",
        "python": "`json.dumps(obj)` / `json.loads(text)`",
    },
    {
        "token": ".map()",
        "regex": r"\.map\s*\(",
        "category": "JS 기초",
        "plain": "배열의 원소를 하나씩 꺼내 새 모양(데이터 또는 JSX 화면 요소)으로 바꿔 새 배열을 만들어요.",
        "analogy": "컨베이어 벨트 위 책마다 가격표를 붙여 새 줄을 만들기",
        "python": "리스트 컴프리헨션 `[f(b) for b in books]`",
    },
    {
        "token": ".filter()",
        "regex": r"\.filter\s*\(",
        "category": "JS 기초",
        "plain": "배열에서 조건이 참(true)인 항목만 남기고 나머지는 걸러 새 배열을 만들어요.",
        "analogy": "체에 걸러 원하는 조건의 항목만 통과시키기",
        "python": "`[b for b in books if b.id != target]`",
    },
    {
        "token": "{ a, b } 구조 분해",
        "regex": r"(?:const|let|\()\s*\{\s*[A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*|\s*=\s*[^}]+)*\s*\}",
        "category": "JS 기초",
        "plain": "객체나 props 안에서 필요한 속성 이름만 쏙 뽑아 바로 변수로 받아요.",
        "analogy": "택배 상자째 받지 않고 필요한 물건 2개만 바로 꺼내 손에 쥐기",
        "python": "딕셔너리 언패킹은 직접 안 되고 `title = book['title']`처럼 꺼냄",
    },
    {
        "token": "... (스프레드 연산자)",
        "regex": r"\.\.\.[A-Za-z_(]",
        "category": "JS 기초",
        "plain": "기존 배열이나 객체 안의 내용물을 펼쳐서 새 배열·객체에 복사할 때 써요 (원본 보호).",
        "analogy": "기존 바구니를 통째로 복사해 새 바구니에 펼쳐 담기",
        "python": "`[*books, new_book]` 또는 `{**a, **b}`",
    },
    {
        "token": "?. / ?? (안전 접근 · 기본값)",
        "regex": r"(\?\.|\?\?)",
        "category": "JS 기초",
        "plain": "`?.`는 앞 값이 비어 있어도 에러 없이 넘어가고, `??`는 null/undefined일 때 기본값을 써요.",
        "analogy": "서랍이 잠겨 있으면 에러 대신 빈손으로 돌아오고(`?.`), 비었으면 예비품 사용(`??`)",
        "python": "`book.get('author', {}).get('name')` / `val if val is not None else '기본'`",
    },
    {
        "token": "=== (엄격 비교)",
        "regex": r"===",
        "category": "JS 기초",
        "plain": "값과 자료형(숫자 vs 문자열)까지 모두 똑같은지 엄격하게 비교해요.",
        "analogy": "글자 '5'와 숫자 5를 엄격하게 구분하는 검수대",
        "python": "파이썬 `==` 자체가 이미 타입까지 비교함",
    },
    {
        "token": "useState()",
        "regex": r"\buseState\s*\(",
        "category": "React 핵심",
        "plain": "컴포넌트가 기억해야 할 데이터(상태) 상자와 그 값을 바꾸는 전용 함수(`set...`)를 만들어요.",
        "analogy": "숫자를 바꾸면 전광판(화면)까지 자동으로 다시 그려 주는 스마트 메모판",
        "python": "일반 변수와 달리 `setX(...)`를 호출해야 화면이 갱신됨",
    },
    {
        "token": "useEffect()",
        "regex": r"\buseEffect\s*\(",
        "category": "React 핵심",
        "plain": "화면이 그려진 뒤 실행할 부수 작업(API 호출, 타이머 등)을 등록해요. 끝의 `[]`가 실행 조건이에요.",
        "analogy": "가게 문을 열자마자 자동으로 실행되는 '오픈 준비 체크리스트'",
        "python": "FastAPI의 `lifespan`/시작 이벤트와 유사한 컴포넌트 생명주기 훅",
    },
    {
        "token": "JSX (<Tag />)",
        "regex": r"<[A-Za-z][A-Za-z0-9]*[\s/>]",
        "category": "React 핵심",
        "plain": "JavaScript 코드 안에서 HTML 태그처럼 화면 구조를 적는 문법이에요. `{}` 안에 JS 값을 넣어요.",
        "analogy": "설계도(HTML)와 동작 제어(JS)를 한 장의 도면에 같이 그리기",
        "python": "Jinja2 템플릿(`{{ title }}`)을 파이썬 함수 `return`에 직접 적은 느낌",
    },
    {
        "token": "key={...}",
        "regex": r"\bkey\s*=\s*\{",
        "category": "React 핵심",
        "plain": "`.map()`으로 목록을 그릴 때 React가 각 항목을 구분하도록 붙이는 고유 번호표예요.",
        "analogy": "교실 학생마다 붙이는 학번 — 누가 추가·삭제됐는지 정확히 추적",
        "python": "DB 기본키(`id`)처럼 항목을 유일하게 식별하는 키",
    },
    {
        "token": "onClick / onChange / onSubmit",
        "regex": r"\b(onClick|onChange|onSubmit)\s*=",
        "category": "React 핵심",
        "plain": "클릭·입력·제출 같은 사용자 행동이 일어났을 때 실행할 함수를 연결해요.",
        "analogy": "초인종을 누르면 연결된 벨이 울리도록 배선하기",
        "python": "콜백 함수 등록 (`button.on_click(handler)`)",
    },
    {
        "token": "e.preventDefault()",
        "regex": r"\.preventDefault\s*\(\s*\)",
        "category": "React 핵심",
        "plain": "폼 제출 시 브라우저가 페이지 전체를 새로고침하는 기본 동작을 막아 SPA 상태를 지켜요.",
        "analogy": "자동 새로고침 스위치를 잠깐 꺼 두고 JS가 직접 API 요청 처리하기",
        "python": "브라우저 전용 개념 (MPA 기본 폼 전송 차단)",
    },
    {
        "token": "`${...}` 템플릿 문자열",
        "regex": r"`[^`]*\$\{",
        "category": "JS 기초",
        "plain": "백틱(`` ` ``) 안에서 `${변수}`로 값을 문자열에 자연스럽게 끼워 넣어요.",
        "analogy": "빈칸 뚫린 안내문에 이름과 숫자를 자동 채우기",
        "python": "파이썬 f-string (`f'{API_BASE}/books'`)",
    },
    {
        "token": "import / export",
        "regex": r"^\s*(import|export)\b",
        "category": "JS 기초",
        "plain": "다른 파일의 컴포넌트·함수를 가져오거나(`import`), 내 함수를 바깥에 공개(`export`)해요.",
        "analogy": "부품 창고에서 꺼내 쓰기(`import`)와 완성 부품을 진열대에 올리기(`export`)",
        "python": "`from api.books import fetch_books`",
    },
    {
        "token": "localStorage",
        "regex": r"\blocalStorage\b",
        "category": "보안/브라우저",
        "plain": "브라우저에 영구 저장되는 키-값 저장소예요. JS로 읽을 수 있어 인증 토큰 보관 시 XSS 위험이 있어요.",
        "analogy": "책상 위 열려 있는 메모지 (누구든 스크립트가 실행되면 읽을 수 있음)",
        "python": "브라우저 저장소 (`F12 → Application` 탭에서 확인)",
    },
    {
        "token": "URLSearchParams",
        "regex": r"\bURLSearchParams\b",
        "category": "HTTP/API",
        "plain": "키-값 객체를 `username=...&password=...` 형식(`x-www-form-urlencoded`)으로 안전하게 인코딩해요.",
        "analogy": "OAuth2 로그인용 종이 신청서 양식에 맞춰 자동 기입",
        "python": "`urllib.parse.urlencode({...})`",
    },
    {
        "token": "undefined",
        "regex": r"\bundefined\b",
        "category": "JS 기초",
        "plain": "값이 아직 정해지지 않은 상태예요. `JSON.stringify`를 하면 해당 속성 자체가 빠져요.",
        "analogy": "신청서에 아예 비워 둔 항목 (포장 시 누락됨)",
        "python": "파이썬에는 없음 (`None`은 `null`에 대응)",
    },
    {
        "token": "console.log / console.table",
        "regex": r"\bconsole\.(log|table|error|warn)\s*\(",
        "category": "JS 기초",
        "plain": "개발자 도구 Console 탭에 값을 글자(`log`)나 표(`table`) 형태로 출력해 확인해요.",
        "analogy": "작업 중 중간 결과를 칠판에 적어 눈으로 확인하기",
        "python": "`print(...)`",
    },
]


# ==============================================================================
# 4. 줄별 초보자 주석 · What-If · 흐름 · 보안(SOC) 분석기
# ==============================================================================
def _explain_line(raw_line: str) -> Tuple[str, str, str]:
    """한 줄의 JS/JSX 코드를 (쉬운 한글 해석, 파이썬 대응 힌트, 종류)로 반환."""
    s = raw_line.strip()
    if not s:
        return ("빈 줄 (코드 문단을 읽기 쉽게 구분)", "", "blank")
    if s.startswith("//") or s.startswith("/*") or s.startswith("*") or s.startswith("{/*"):
        return ("주석 — 컴퓨터가 실행하지 않는 사람용 메모예요.", "# 파이썬 주석과 동일", "comment")

    # import
    m = re.match(r"^import\s+(.+?)\s+from\s+['\"]([^'\"]+)['\"]", s)
    if m:
        what, src = m.group(1), m.group(2)
        return (
            f"'{src}' 모듈에서 {what}을(를) 가져와 이 파일에서 쓸 준비를 해요.",
            f"from {src} import ...",
            "import",
        )

    # export default function / function Component
    m = re.match(r"^(?:export\s+default\s+|export\s+)?(?:async\s+)?function\s+([A-Za-z_]\w*)\s*\(([^)]*)\)", s)
    if m:
        name, args = m.group(1), m.group(2).strip()
        is_comp = name[0].isupper()
        if is_comp:
            arg_txt = f"부모가 넘겨준 props({args})를 받아 " if args else ""
            return (
                f"React 컴포넌트 '{name}' 정의를 시작해요. {arg_txt}화면을 반환해요.",
                f"def {name}({args}):",
                "component",
            )
        return (
            f"함수 '{name}'을(를) 정의해요. 괄호 안({args or '없음'})은 입력 재료예요.",
            f"def {name}({args}):",
            "logic",
        )

    # useState
    m = re.search(r"const\s*\[\s*(\w+)\s*,\s*(\w+)\s*\]\s*=\s*useState\s*\((.*)\)", s)
    if m:
        val, setter, init = m.group(1), m.group(2), m.group(3).strip()
        return (
            f"React 상태 상자 '{val}'을(를) 초기값({init or '빈값'})으로 만들어요. 값을 바꿀 땐 반드시 '{setter}()'를 호출해야 화면이 갱신돼요.",
            f"{val} = {init or 'None'}  # 단, 변경 시 화면 자동 갱신",
            "state",
        )

    # useEffect
    if "useEffect(" in s:
        return (
            "화면이 그려진 뒤 실행할 작업(API 조회 등)을 등록하는 React 훅(useEffect)을 시작해요.",
            "컴포넌트 시작/변경 시 자동 실행 예약",
            "hook",
        )

    # dependency array ending useEffect
    if re.match(r"^\}\s*,\s*\[[^\]]*\]\s*\)\s*;?$", s):
        if "[]" in s:
            return (
                "useEffect의 의존성 배열이 빈 `[]`이므로, 컴포넌트가 처음 화면에 나타날 때 딱 1번만 실행돼요.",
                "초기 1회만 실행 (on_startup)",
                "hook",
            )
        return (
            "대괄호 `[...]` 안에 적은 값이 바뀔 때마다 위 useEffect 블록이 다시 실행돼요.",
            "지정 변수 변경 감지 시 재실행",
            "hook",
        )

    # fetch / apiFetch
    if re.search(r"\b(fetch|apiFetch)\s*\(", s):
        return (
            "백엔드(FastAPI) 서버에 비동기 HTTP 요청을 보내고 응답을 기다려요.",
            "res = await client.request(...)",
            "api",
        )

    # response.json()
    if ".json()" in s:
        return (
            "서버가 보낸 JSON 문자열 본문을 자바스크립트 객체·배열로 변환(역직렬화)해요.",
            "data = response.json()",
            "api",
        )

    # 204 check
    if "204" in s and ("status" in s or "if" in s):
        return (
            "응답이 204 No Content(본문 없는 성공)인지 확인해요. 이때는 response.json()을 부르지 않고 건너뛰어요.",
            "if response.status_code == 204:",
            "api",
        )

    # !response.ok
    if re.search(r"!\s*\w+\.ok\b", s):
        return (
            "HTTP 상태 코드가 2xx 성공 범위가 아닐 때(4xx/5xx) 실패로 판단해 예외를 던져요.",
            "response.raise_for_status()",
            "api",
        )

    # JSON.stringify / parse
    if "JSON.stringify(" in s:
        return (
            "JS 객체를 서버로 보낼 수 있는 JSON 문자열로 포장(직렬화)해요. 값이 undefined인 속성은 자동 제외돼요.",
            "json.dumps(obj)",
            "api",
        )
    if "JSON.parse(" in s:
        return (
            "JSON 문자열을 다시 점(`.`)으로 꺼내 쓸 수 있는 JS 객체로 복원(역직렬화)해요.",
            "json.loads(text)",
            "api",
        )

    # preventDefault
    if "preventDefault()" in s:
        return (
            "폼 제출 시 브라우저가 페이지 전체를 새로고침하는 기본 동작을 막아 React 상태를 유지해요.",
            "SPA 화면 유지 (새로고침 차단)",
            "event",
        )

    # localStorage
    if "localStorage." in s:
        return (
            "브라우저의 localStorage 저장소에 값을 읽거나 써요. (인증 토큰 저장 시 XSS 탈취 주의!)",
            "브라우저 F12 → Application 탭 저장소",
            "security",
        )

    # dangerouslySetInnerHTML
    if "dangerouslySetInnerHTML" in s or ".innerHTML" in s:
        return (
            "문자열을 HTML 태그 그대로 DOM에 삽입해요. 외부 입력값이 들어가면 XSS 취약점이 발생해요!",
            "보안(SOC) HIGH 위험 패턴",
            "security",
        )

    # .map / .filter
    if ".map(" in s:
        return (
            "배열 항목을 하나씩 꺼내 새 데이터나 JSX 화면 요소 목록으로 변환해요.",
            "[변환(x) for x in items]",
            "logic",
        )
    if ".filter(" in s:
        return (
            "조건을 만족하는 항목만 남기고 나머지는 걸러 새 배열을 만들어요.",
            "[x for x in items if 조건]",
            "logic",
        )

    # setState call
    m = re.match(r"^(set[A-Z]\w*)\s*\((.*)\)\s*;?$", s)
    if m:
        return (
            f"상태 변경 함수 '{m.group(1)}'을(를) 호출해 값을 바꾸고, React가 화면을 다시 그리게 신호를 보내요.",
            f"상태 업데이트 → 자동 재렌더링",
            "state",
        )

    # event handler definition
    m = re.match(r"^const\s+(handle\w+|on[A-Z]\w*)\s*=\s*(async\s*)?\(([^)]*)\)\s*=>", s)
    if m:
        return (
            f"사용자 이벤트 처리 함수 '{m.group(1)}'을(를) 화살표 함수로 정의해요.",
            f"def {m.group(1)}({m.group(3)}):",
            "event",
        )

    # console.log / table
    if "console.table(" in s:
        return (
            "객체 배열 데이터를 개발자 도구 Console 탭에 깔끔한 표 형태로 출력해요.",
            "표 형태로 출력 (print table)",
            "logic",
        )
    if "console.log(" in s:
        return (
            "개발자 도구 Console 탭에 현재 변수 값을 출력해 디버깅해요.",
            "print(...)",
            "logic",
        )

    # return JSX / return
    if s == "return (" or s.startswith("return <"):
        return (
            "이 컴포넌트가 화면에 실제로 그려 줄 JSX(HTML 모양의 UI) 반환을 시작해요.",
            "화면에 그릴 UI 반환",
            "return",
        )
    if s.startswith("return "):
        return (
            "함수의 계산 결과를 호출한 쪽으로 돌려주고 함수를 끝내요.",
            s.rstrip(";"),
            "return",
        )

    # try / catch / finally
    if s.startswith("try {"):
        return ("오류가 날 수 있는 API 통신 등 작업을 안전하게 시도하는 블록을 열어요.", "try:", "logic")
    if s.startswith("} catch") or s.startswith("catch"):
        return ("위 try 안에서 실패·예외가 발생했을 때 화면이 멈추지 않게 잡아 처리해요.", "except Exception as err:", "logic")
    if s.startswith("} finally") or s.startswith("finally"):
        return ("성공이든 실패든 마지막에 무조건 실행되는 마무리 구역이에요 (예: 로딩 끝).", "finally:", "logic")

    # if statement
    if s.startswith("if (") or s.startswith("if("):
        return ("괄호 안의 조건이 참(true)일 때만 실행되는 분기문이에요.", "if 조건:", "logic")

    # JSX element line
    m = re.match(r"^<([A-Za-z][A-Za-z0-9]*)\b([^>]*)>", s)
    if m:
        tag, attrs = m.group(1), m.group(2)
        if tag[0].isupper():
            return (
                f"자식 React 컴포넌트 '<{tag}>'을(를) 화면에 배치하고 필요한 속성(props)을 넘겨줘요.",
                f"하위 부품 {tag} 조립",
                "jsx",
            )
        extras = []
        if "onClick=" in attrs:
            extras.append("클릭 이벤트 연결")
        if "onChange=" in attrs:
            extras.append("입력 변경 감지")
        if "onSubmit=" in attrs:
            extras.append("폼 제출 연결")
        if "key=" in attrs:
            extras.append("고유 key 지정")
        note = f" ({', '.join(extras)})" if extras else ""
        return (f"HTML/JSX 요소 '<{tag}>'을(를) 화면에 그려요{note}.", "", "jsx")

    if s.startswith("</"):
        return ("열었던 JSX 태그 블록을 닫아요.", "", "jsx")

    # const / let general
    m = re.match(r"^(const|let)\s+(.+?)\s*=\s*(.+)$", s)
    if m:
        kw, lhs, rhs = m.group(1), m.group(2), m.group(3).rstrip(";")
        py_note = f"{lhs} = ..." if not lhs.startswith("{") else "딕셔너리에서 값 꺼내기"
        return (
            f"'{lhs}' 이름표({kw})를 만들고 오른쪽 계산 결과를 담아 둬요.",
            py_note,
            "logic",
        )

    if s in ("}", "};", ");", ")", "]", "];", "});", "}, []);"):
        return ("열어 둔 코드 블록 또는 괄호를 닫아요.", "", "logic")

    return ("자바스크립트 표현식 또는 JSX 내부 내용을 실행·표시해요.", "", "logic")


def analyze_js_code(code: str, filename: str = "snippet.jsx") -> Dict[str, Any]:
    """JS/JSX 코드를 정적 분석해 줄별 해설, 단어 사전, What-If, 실행 흐름, 보안 점검 결과를 반환."""
    raw_lines = code.splitlines()
    lines_out = []
    for idx, line in enumerate(raw_lines, start=1):
        summary, py_hint, kind = _explain_line(line)
        lines_out.append({
            "no": idx,
            "code": line,
            "summary": summary,
            "py_hint": py_hint,
            "kind": kind,
        })

    # 1) 등장한 단어/문법 감지
    vocab_found = []
    for rule in VOCAB_RULES:
        matched_lines = []
        for idx, line in enumerate(raw_lines, start=1):
            if re.search(rule["regex"], line):
                matched_lines.append(idx)
        if matched_lines:
            vocab_found.append({
                "token": rule["token"],
                "category": rule["category"],
                "plain": rule["plain"],
                "analogy": rule["analogy"],
                "python": rule["python"],
                "lines": matched_lines[:8],
            })

    # 2) What-If 원리 카드 자동 생성
    what_if: List[Dict[str, str]] = []
    if re.search(r"\bawait\b", code):
        what_if.append({
            "title": "await를 빼먹으면 어떻게 될까요?",
            "why": "fetch()나 response.json()은 즉시 데이터가 아니라 '미래에 도착할 약속(Promise)' 객체를 돌려줘요.",
            "breakage": "await 없이 `page.items`를 읽으면 `undefined`가 나와 화면이 깨지거나 TypeError가 발생해요.",
            "badge": "비동기 원리",
        })
    if re.search(r"\buseState\s*\(", code):
        what_if.append({
            "title": "set함수 대신 변수 값을 직접 바꾸면 어떻게 될까요?",
            "why": "React는 `setBooks(...)` 같은 상태 변경 함수가 호출될 때만 '데이터가 바뀌었네, DOM을 다시 그리자!'고 알아채요.",
            "breakage": "`books.push(newBook)`처럼 직접 수정하면 메모리 속 배열은 바뀌어도 브라우저 화면은 전혀 변하지 않아요.",
            "badge": "React 핵심",
        })
    if re.search(r"\buseEffect\s*\(", code):
        what_if.append({
            "title": "useEffect 끝의 의존성 배열 `[]`을 빼먹으면?",
            "why": "`[]`는 '처음 화면이 열릴 때 1번만 실행해'라는 안전장치예요.",
            "breakage": "`[]`가 없고 안에서 `setState`를 부르면 [렌더링 → API 호출 → setState → 재렌더링] 무한 루프가 터져 FastAPI 서버에 요청이 폭주해요!",
            "badge": "무한 루프 주의",
        })
    if re.search(r"\.map\s*\(", code) and re.search(r"<[A-Za-z]", code):
        what_if.append({
            "title": "목록 렌더링(.map)에서 key 속성을 빼먹으면?",
            "why": "React는 책이 추가·삭제될 때 어떤 항목이 바뀌었는지 `key={book.id}`로 식별해요.",
            "breakage": "key가 없거나 배열 인덱스만 쓰면 입력창 값이 엉뚱한 줄로 밀리거나 불필요한 DOM 재조립이 일어나요.",
            "badge": "목록 렌더링",
        })
    if "204" in code or "DELETE" in code:
        what_if.append({
            "title": "204 No Content 응답에 response.json()을 호출하면?",
            "why": "도서 삭제·로그아웃 같은 204 응답은 성공이지만 본문(Body)이 완전히 비어 있어요.",
            "breakage": "빈 문자열을 JSON으로 파싱하려다 `SyntaxError: Unexpected end of JSON input` 오류가 발생해요.",
            "badge": "HTTP 204 함정",
        })
    if "JSON.stringify" in code:
        what_if.append({
            "title": "객체에 undefined vs null을 넣으면 서버에 어떻게 갈까요?",
            "why": "JSON 표준에는 `undefined` 타입이 없고 `null`만 존재해요.",
            "breakage": "`undefined` 속성은 직렬화 시 아예 빠져서 전송되고, `null`은 `\"key\": null`로 전송돼 PATCH 수정 결과가 달라져요.",
            "badge": "JSON 직렬화",
        })
    if "onSubmit" in code:
        what_if.append({
            "title": "폼 제출에서 e.preventDefault()를 빼먹으면?",
            "why": "HTML `<form>`의 원래 기본 동작은 서버로 페이지를 통째로 새로고침(MPA 방식)하는 거예요.",
            "breakage": "버튼을 누르는 순간 브라우저가 새로고침되어 React의 모든 상태(`useState`)가 초기화돼요.",
            "badge": "SPA 폼 제어",
        })
    if "x-www-form-urlencoded" in code:
        what_if.append({
            "title": "로그인(/auth/token)을 JSON으로 보내면 어떻게 될까요?",
            "why": "FastAPI의 OAuth2 비밀번호 폼은 표준상 `application/x-www-form-urlencoded` 형식을 기대해요.",
            "breakage": "Content-Type이 맞지 않으면 백엔드가 `422 Unprocessable Entity` 오류로 요청을 거절해요.",
            "badge": "FastAPI 연동",
        })
    if re.search(r"\.\.\.[A-Za-z_(]", code):
        what_if.append({
            "title": "스프레드(...books) 대신 기존 배열에 push()하면?",
            "why": "React는 배열 안의 내용물이 아니라 '새 배열 주소로 바뀌었는지'를 보고 화면을 다시 그려요.",
            "breakage": "원본 배열에 직접 push()하면 React가 변화를 감지하지 못해 화면이 갱신되지 않는 버그가 생겨요.",
            "badge": "불변성 원리",
        })
    if re.search(r"(\?\.|\?\?)", code):
        what_if.append({
            "title": "?.(옵셔널 체이닝) 없이 깊은 속성을 읽으면?",
            "why": "API 응답에서 author나 memo 같은 선택 필드가 null/undefined로 올 수 있어요.",
            "breakage": "`book.author.name`처럼 바로 점을 찍으면 `TypeError: Cannot read properties of undefined`로 화면 전체가 하얗게 멈춰요.",
            "badge": "런타임 크래시 방어",
        })
    if "===" in code:
        what_if.append({
            "title": "=== 대신 ==를 쓰면 어떤 함정에 빠질까요?",
            "why": "JS의 `==`는 타입이 달라도 알아서 바꿔 비교(`'0' == 0` → true, `false == 0` → true)해요.",
            "breakage": "입력창 문자열 `'200'`과 숫자 `200`, 빈 값 비교에서 의도치 않은 분기가 통과되는 버그가 발생해요.",
            "badge": "JS 비교 함정",
        })
    if "dangerouslySetInnerHTML" in code or ".innerHTML" in code:
        what_if.append({
            "title": "외부 로그를 innerHTML / dangerouslySetInnerHTML로 넣으면?",
            "why": "React 기본 `{변수}` 출력은 태그를 글자로 바꿔(이스케이프) 안전하지만, 이 속성은 HTML을 그대로 실행해요.",
            "breakage": "공격자가 심은 이벤트 핸들러가 관제 PC 브라우저에서 실행되어 세션·토큰이 탈취(XSS)될 수 있어요.",
            "badge": "SOC 보안",
        })

    # 3) 실행 흐름 단계 추출
    flow_steps: List[Dict[str, Any]] = []
    step_checks = [
        ("모듈·컴포넌트 불러오기", "import", r"^\s*import\s+"),
        ("컴포넌트 / 함수 진입", "component", r"function\s+[A-Z]\w*"),
        ("상태(State) 상자 초기화", "state", r"\buseState\s*\("),
        ("화면 로드 후 부수 효과(useEffect)", "hook", r"\buseEffect\s*\("),
        ("백엔드(FastAPI) HTTP 요청", "api", r"\b(fetch|apiFetch)\s*\("),
        ("JSON 직렬화 · 역직렬화 처리", "api", r"(JSON\.(stringify|parse)|\.json\s*\()"),
        ("배열 데이터 필터·가공", "logic", r"\.(filter|map|reduce)\s*\("),
        ("사용자 이벤트 핸들러 대기", "event", r"\b(onClick|onSubmit|onChange|handle\w+)\b"),
        ("최종 화면(JSX) DOM 렌더링", "jsx", r"return\s*\(?[\s\n]*<"),
    ]
    for title, kind, pat in step_checks:
        hit_lines = [i for i, l in enumerate(raw_lines, 1) if re.search(pat, l)]
        if hit_lines:
            flow_steps.append({
                "title": title,
                "kind": kind,
                "line": hit_lines[0],
                "count": len(hit_lines),
            })

    # 4) 버그 & 보안(SOC) 정적 진단
    audits: List[Dict[str, Any]] = []
    for idx, line in enumerate(raw_lines, start=1):
        s = line.strip()
        if s.startswith("//") or s.startswith("{/*"):
            continue
        if "dangerouslySetInnerHTML" in line or ".innerHTML" in line:
            audits.append({
                "severity": "HIGH",
                "line": idx,
                "title": "XSS 위험: HTML 직접 삽입 감지",
                "detail": "외부 입력·로그를 그대로 넣으면 스크립트가 실행될 수 있어요. React 기본 `{텍스트}` 출력이나 `textContent`를 사용하세요.",
            })
        if re.search(r"(localStorage|sessionStorage)\.setItem\s*\([^)]*(token|jwt|auth|secret|key)", line, re.I):
            audits.append({
                "severity": "HIGH",
                "line": idx,
                "title": "SOC 보안 경고: 브라우저 저장소(localStorage)에 인증 토큰 보관",
                "detail": "localStorage는 JS에서 읽을 수 있어 XSS 발생 시 토큰이 즉시 탈취돼요. 실무에서는 HttpOnly + Secure + SameSite 쿠키 전략을 우선 검토하세요.",
            })
        if re.search(r"(api_?key|secret|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{8,}['\"]", line, re.I):
            audits.append({
                "severity": "HIGH",
                "line": idx,
                "title": "SPA 번들 시크릿 하드코딩 의심",
                "detail": "React JS 번들은 사용자 브라우저로 전체 전송되므로 비밀키가 100% 노출돼요. 비밀키는 반드시 FastAPI 백엔드 서버에만 두세요.",
            })
        if re.search(r"(?<![=!<>])==(?!=)", line):
            audits.append({
                "severity": "INFO",
                "line": idx,
                "title": "느슨한 비교(==) 사용",
                "detail": "`==`는 자동 형변환('5' == 5 → true) 함정이 있어요. 값과 타입을 함께 비교하는 `===` 사용을 권장해요.",
            })
        if re.search(r"\bvar\s+\w+", line):
            audits.append({
                "severity": "INFO",
                "line": idx,
                "title": "구식 변수 선언(var) 감지",
                "detail": "`var`는 스코프 버그 위험이 커요. 기본적으로 `const`, 값 변경이 필요할 때만 `let`을 쓰세요.",
            })

    # 멀티라인 규칙 체크
    # (a) useEffect 의존성 배열 누락 체크
    for m in re.finditer(r"useEffect\s*\(\s*\(\s*\)\s*=>\s*\{", code):
        start_pos = m.start()
        line_no = code[:start_pos].count("\n") + 1
        tail = code[start_pos : start_pos + 700]
        if not re.search(r"\}\s*,\s*\[", tail):
            audits.append({
                "severity": "MED",
                "line": line_no,
                "title": "useEffect 의존성 배열([]) 누락 의심",
                "detail": "두 번째 인자 `[]`가 없으면 매 렌더링마다 실행돼 상태 변경과 맞물려 무한 API 호출 루프가 생길 수 있어요.",
            })

    # (b) .map() JSX key 누락 체크
    for m in re.finditer(r"\.map\s*\([^)]*\)\s*=>\s*\(?[\s\n]*<([A-Za-z][A-Za-z0-9]*)([^>]*)>", code):
        attrs = m.group(2)
        if "key=" not in attrs:
            line_no = code[: m.start()].count("\n") + 1
            audits.append({
                "severity": "MED",
                "line": line_no,
                "title": f"목록 렌더링(.map)의 <{m.group(1)}>에 key 속성 누락",
                "detail": "React가 목록 항목의 추가·삭제를 정확히 추적할 수 있도록 고유한 `key={item.id}`를 붙여 주세요.",
            })

    # (c) HTML <form onSubmit=...> 에서 preventDefault 누락 (커스텀 컴포넌트 props 제외)
    if re.search(r"<form\b[^>]*onSubmit=", code) and "preventDefault" not in code:
        line_no = next((i for i, l in enumerate(raw_lines, 1) if re.search(r"<form\b[^>]*onSubmit=", l)), 1)
        audits.append({
            "severity": "MED",
            "line": line_no,
            "title": "폼 onSubmit에서 e.preventDefault() 미감지",
            "detail": "폼 제출 핸들러에서 `e.preventDefault()`를 호출하지 않으면 페이지 전체가 새로고침돼 React 상태가 초기화될 수 있어요.",
        })

    # (d) fetch 후 response.ok 미확인
    if re.search(r"\bfetch\s*\(", code) and ".ok" not in code and ".status" not in code:
        line_no = next((i for i, l in enumerate(raw_lines, 1) if re.search(r"\bfetch\s*\(", l)), 1)
        audits.append({
            "severity": "INFO",
            "line": line_no,
            "title": "fetch() 응답 상태 코드(response.ok / 204) 확인 권장",
            "detail": "fetch는 401·404·500 오류에서도 자동으로 catch로 가지 않아요. `if (!res.ok)`와 `204 No Content` 분기를 넣어 두면 안전해요.",
        })

    # 건강 점수 계산
    deduct = sum(22 if a["severity"] == "HIGH" else 12 if a["severity"] == "MED" else 4 for a in audits)
    health_score = max(15, 100 - deduct)

    # 메타데이터 (컴포넌트/훅/API/Props 요약)
    hooks = sorted(set(re.findall(r"\b(use[A-Z]\w*)\s*\(", code)))
    api_calls = extract_api_calls(code)
    props = extract_props(code)
    child_components = sorted(set(re.findall(r"<([A-Z][A-Za-z0-9]*)\b", code)) - {"React"})

    return {
        "filename": filename,
        "line_count": len(raw_lines),
        "lines": lines_out,
        "vocab": vocab_found,
        "what_if": what_if,
        "flow_steps": flow_steps,
        "audits": audits,
        "health_score": health_score,
        "meta": {
            "hooks": hooks,
            "props": props,
            "api_calls": api_calls,
            "child_components": child_components,
        },
    }


def extract_props(code: str) -> List[str]:
    m = re.search(r"function\s+[A-Z]\w*\s*\(\s*\{([^}]+)\}\s*\)", code)
    if not m:
        m = re.search(r"const\s+[A-Z]\w*\s*=\s*\(\s*\{([^}]+)\}\s*\)\s*=>", code)
    if not m:
        return []
    raw_items = [p.strip().split("=")[0].strip() for p in m.group(1).split(",")]
    return [p for p in raw_items if p and re.match(r"^[A-Za-z_]\w*$", p)]


def normalize_endpoint(path: str) -> str:
    """`/books/7?limit=3` 또는 `/books/${bookId}` -> `/books/{param}` 형태로 정규화."""
    p = path.strip()
    p = re.sub(r"^https?://[^/]+", "", p)
    p = re.sub(r"^\$\{[^}]+\}", "", p)
    p = p.split("?")[0]
    if not p.startswith("/"):
        p = "/" + p
    # 템플릿 변수 `${id}` -> `{param}`
    p = re.sub(r"\$\{[^}]+\}", "{param}", p)
    # FastAPI `{book_id}` -> `{param}`
    p = re.sub(r"\{[^}]+\}", "{param}", p)
    # 숫자 ID `/7` -> `/{param}`
    p = re.sub(r"/\d+(?=/|$)", "/{param}", p)
    p = re.sub(r"/+", "/", p).rstrip("/") or "/"
    return p


def extract_api_calls(code: str) -> List[Dict[str, str]]:
    """코드 안의 fetch / apiFetch / axios 호출을 추출."""
    calls: List[Dict[str, str]] = []
    seen = set()

    # fetch / apiFetch
    for m in re.finditer(r"\b(?:fetch|apiFetch)\s*\(\s*([`'\"])([^`'\"]+)\1(?:\s*,\s*\{([^}]{0,260})\})?", code, re.S):
        raw_url = m.group(2)
        opts = m.group(3) or ""
        method_m = re.search(r"method\s*:\s*['\"]([A-Za-z]+)['\"]", opts)
        method = method_m.group(1).upper() if method_m else "GET"
        norm = normalize_endpoint(raw_url)
        key = (method, norm)
        if key not in seen and ("/" in raw_url):
            seen.add(key)
            calls.append({"method": method, "raw": raw_url, "normalized": norm})

    # axios.get / post / patch / delete
    for m in re.finditer(r"\baxios\.(get|post|put|patch|delete)\s*\(\s*([`'\"])([^`'\"]+)\2", code, re.I):
        method = m.group(1).upper()
        raw_url = m.group(3)
        norm = normalize_endpoint(raw_url)
        key = (method, norm)
        if key not in seen:
            seen.add(key)
            calls.append({"method": method, "raw": raw_url, "normalized": norm})

    return calls


# ==============================================================================
# 5. React + FastAPI 프로젝트 폴더 스캐너 (실시간 지도 & 풀스택 연결)
# ==============================================================================
IGNORE_DIRS = {"node_modules", ".git", "dist", "build", ".venv", "venv", "__pycache__", ".next", ".vite", "coverage"}
REACT_EXTS = {".js", ".jsx", ".ts", ".tsx"}


def classify_react_lane(rel_path: str, code: str) -> str:
    low = rel_path.lower().replace("\\", "/")
    name = Path(low).name
    if name in ("main.jsx", "main.tsx", "main.js", "index.jsx", "index.js", "app.jsx", "app.tsx", "app.js"):
        return "entry"
    if "/pages/" in f"/{low}" or name.endswith("page.jsx") or name.endswith("page.tsx"):
        return "page"
    if any(seg in f"/{low}" for seg in ("/api/", "/services/", "/hooks/", "/utils/", "/lib/", "/store/")):
        return "api"
    if "/components/" in f"/{low}" or re.search(r"return\s*\(?[\s\n]*<[A-Za-z]", code):
        return "component"
    return "api"


def resolve_relative_import(from_rel: str, imp_path: str, known_paths: set) -> Optional[str]:
    if not imp_path.startswith("."):
        return None
    base_dir = Path(from_rel).parent
    joined = os.path.normpath(str(base_dir / imp_path)).replace("\\", "/")
    candidates = [joined]
    for ext in (".jsx", ".js", ".tsx", ".ts", "/index.jsx", "/index.js", "/index.tsx", "/index.ts"):
        candidates.append(joined + ext)
    for c in candidates:
        if c in known_paths:
            return c
    return None


def parse_fastapi_file(rel_path: str, code: str) -> Dict[str, Any]:
    prefix_m = re.search(r"APIRouter\s*\([^)]*prefix\s*=\s*['\"]([^'\"]+)['\"]", code)
    prefix = prefix_m.group(1) if prefix_m else ""
    routes: List[Dict[str, str]] = []
    pat = re.compile(
        r"@(?:router|app)\.(get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]*)['\"][^)]*\)\s*(?:async\s+)?def\s+([A-Za-z_]\w*)",
        re.S,
    )
    for m in pat.finditer(code):
        method = m.group(1).upper()
        sub = m.group(2)
        fn = m.group(3)
        full_path = (prefix.rstrip("/") + "/" + sub.lstrip("/")).rstrip("/") or "/"
        routes.append({
            "method": method,
            "path": full_path,
            "normalized": normalize_endpoint(full_path),
            "handler": fn,
        })
    return {
        "id": f"be::{rel_path}",
        "label": Path(rel_path).name,
        "path": rel_path,
        "lane": "backend",
        "routes": routes,
        "code": code,
        "line_count": len(code.splitlines()),
        "mtime": 0.0,
    }


def scan_workspace(react_dir: Optional[str], fastapi_dir: Optional[str]) -> Dict[str, Any]:
    """실제 로컬 폴더 또는 데모 프로젝트를 스캔해 노드·간선·통계를 생성."""
    is_demo = not react_dir
    react_sources: Dict[str, Tuple[str, float]] = {}
    fastapi_sources: Dict[str, Tuple[str, float]] = {}

    if is_demo:
        now = time.time()
        for rel, code in DEMO_REACT_FILES.items():
            react_sources[rel] = (code, now)
        for rel, code in DEMO_FASTAPI_FILES.items():
            fastapi_sources[rel] = (code, now)
    else:
        r_root = Path(react_dir).expanduser().resolve()
        if r_root.is_dir():
            for root, dirs, files in os.walk(r_root):
                dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
                for fname in sorted(files):
                    p = Path(root) / fname
                    if p.suffix.lower() in REACT_EXTS:
                        rel = p.relative_to(r_root).as_posix()
                        try:
                            text = p.read_text(encoding="utf-8", errors="replace")
                            react_sources[rel] = (text, p.stat().st_mtime)
                        except OSError:
                            continue
        if fastapi_dir:
            f_root = Path(fastapi_dir).expanduser().resolve()
            if f_root.is_dir():
                for root, dirs, files in os.walk(f_root):
                    dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
                    for fname in sorted(files):
                        p = Path(root) / fname
                        if p.suffix.lower() == ".py":
                            rel = p.relative_to(f_root).as_posix()
                            try:
                                text = p.read_text(encoding="utf-8", errors="replace")
                                if "@router." in text or "@app." in text:
                                    fastapi_sources[rel] = (text, p.stat().st_mtime)
                            except OSError:
                                continue

    known_react_paths = set(react_sources.keys())
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, str]] = []
    edge_set = set()
    latest_mtime = 0.0

    # React 파일 노드 생성
    for rel, (code, mtime) in sorted(react_sources.items()):
        latest_mtime = max(latest_mtime, mtime)
        lane = classify_react_lane(rel, code)
        analysis = analyze_js_code(code, filename=rel)
        high_cnt = sum(1 for a in analysis["audits"] if a["severity"] == "HIGH")
        med_cnt = sum(1 for a in analysis["audits"] if a["severity"] == "MED")
        nodes.append({
            "id": f"fe::{rel}",
            "label": Path(rel).stem,
            "filename": Path(rel).name,
            "path": rel,
            "lane": lane,
            "mtime": mtime,
            "line_count": analysis["line_count"],
            "health_score": analysis["health_score"],
            "high_audits": high_cnt,
            "med_audits": med_cnt,
            "hooks": analysis["meta"]["hooks"],
            "props": analysis["meta"]["props"],
            "api_calls": analysis["meta"]["api_calls"],
            "child_components": analysis["meta"]["child_components"],
            "analysis": analysis,
        })

        # import 간선 추출
        for m in re.finditer(r"import\s+[^;]+?\s+from\s+['\"]([^'\"]+)['\"]", code):
            target = resolve_relative_import(rel, m.group(1), known_react_paths)
            if target:
                ek = (f"fe::{rel}", f"fe::{target}", "import")
                if ek not in edge_set:
                    edge_set.add(ek)
                    edges.append({"from": ek[0], "to": ek[1], "kind": "import", "label": "import"})

    # FastAPI 라우터 노드 생성 및 엔드포인트 인덱스 구축
    route_index: Dict[Tuple[str, str], str] = {}
    path_only_index: Dict[str, str] = {}
    for rel, (code, mtime) in sorted(fastapi_sources.items()):
        latest_mtime = max(latest_mtime, mtime)
        be_node = parse_fastapi_file(rel, code)
        if not be_node["routes"]:
            continue
        be_node["mtime"] = mtime
        nodes.append(be_node)
        for r in be_node["routes"]:
            route_index[(r["method"], r["normalized"])] = be_node["id"]
            path_only_index[r["normalized"]] = be_node["id"]

    # React API 호출 -> FastAPI 라우터 풀스택 연결 간선 생성 (동일 파일 쌍의 다중 엔드포인트 병합)
    api_edge_labels: Dict[Tuple[str, str], List[str]] = {}
    fullstack_links = 0
    for node in nodes:
        if node["lane"] == "backend":
            continue
        for call in node.get("api_calls", []):
            be_id = route_index.get((call["method"], call["normalized"])) or path_only_index.get(call["normalized"])
            if be_id:
                lbl = f"{call['method']} {call['normalized']}"
                pair = (node["id"], be_id)
                api_edge_labels.setdefault(pair, [])
                if lbl not in api_edge_labels[pair]:
                    api_edge_labels[pair].append(lbl)
                    fullstack_links += 1

    for (src_id, dst_id), labels in api_edge_labels.items():
        edges.append({"from": src_id, "to": dst_id, "kind": "api", "label": " · ".join(labels)})

    total_high = sum(n.get("high_audits", 0) for n in nodes if n["lane"] != "backend")
    total_med = sum(n.get("med_audits", 0) for n in nodes if n["lane"] != "backend")

    return {
        "is_demo": is_demo,
        "react_dir": react_dir or "(내장 데모: 도서 관리 + 관제 프론트엔드)",
        "fastapi_dir": fastapi_dir or ("(내장 데모: FastAPI book-api 라우터)" if is_demo else ""),
        "signature": f"{len(nodes)}:{len(edges)}:{latest_mtime:.3f}",
        "stats": {
            "react_files": sum(1 for n in nodes if n["lane"] != "backend"),
            "backend_routers": sum(1 for n in nodes if n["lane"] == "backend"),
            "fullstack_links": fullstack_links,
            "high_audits": total_high,
            "med_audits": total_med,
        },
        "nodes": nodes,
        "edges": edges,
    }


# ==============================================================================
# 5-B. 종합 문법 사전 (28종) · 토큰 사전 · 8종 함수 동작 애니메이션 데이터
# ==============================================================================
TOKEN_GLOSSARY: Dict[str, Dict[str, str]] = {'const': {'label': 'const (상수 선언)', 'cat': 'JS 기초', 'plain': '다시 바꾸지 않을 변수 이름표를 만들어요. React에서는 90% 이상 const를 기본으로 써요.', 'analogy': '네임펜으로 적은 상자 이름표', 'python': '파이썬은 키워드 없이 `x = 1` (재할당 제한 없음)'}, 'let': {'label': 'let (가변 변수)', 'cat': 'JS 기초', 'plain': '나중에 값이 바뀔 수 있는 변수를 선언해요. (구식 var 대신 사용)', 'analogy': '지우개 달린 연필로 적은 이름표', 'python': '파이썬 일반 변수 `count = 0`'}, '=>': {'label': '=> (화살표 함수)', 'cat': 'JS 기초', 'plain': '`(입력) => 결과` 형태로 함수를 짧게 적는 문법이에요. 이벤트 핸들러와 .map()에서 필수예요.', 'analogy': '긴 요리책 대신 한 줄짜리 요약 레시피', 'python': "`lambda b: b['title']`"}, '...': {'label': '... (스프레드 연산자)', 'cat': 'JS 기초', 'plain': '기존 배열이나 객체 안의 내용물을 펼쳐서 새 배열·객체로 복사해요. 원본을 건드리지 않아요.', 'analogy': '기존 바구니를 통째로 복사해 새 바구니에 펼쳐 담기', 'python': "`[*books, new_book]` 또는 `{**user, 'role': 'admin'}`"}, '?.': {'label': '?. (옵셔널 체이닝)', 'cat': 'JS 기초', 'plain': '앞의 값이 null이나 undefined여도 에러를 내지 않고 안전하게 undefined를 돌려줘요.', 'analogy': '서랍이 비어 있으면 에러 대신 조용히 빈손으로 돌아오기', 'python': "`book.get('author', {}).get('name')`"}, '??': {'label': '?? (널 병합 연산자)', 'cat': 'JS 기초', 'plain': '왼쪽 값이 null 또는 undefined일 때만 오른쪽 기본값을 사용해요. (0이나 빈 문자열은 유지!)', 'analogy': '비어 있을 때만 꺼내 쓰는 예비품', 'python': "`val if val is not None else '기본값'`"}, '===': {'label': '=== (엄격 일치 비교)', 'cat': 'JS 기초', 'plain': '값과 자료형(숫자 vs 문자열)까지 모두 똑같은지 비교해요. `==` 대신 항상 `===`를 써요.', 'analogy': "글자 '5'와 숫자 5를 엄격히 구분하는 검수대", 'python': '파이썬의 `==` 자체가 이미 타입까지 비교함'}, '!==': {'label': '!== (엄격 불일치 비교)', 'cat': 'JS 기초', 'plain': '값 또는 자료형이 다른지 엄격하게 비교해요. 삭제 필터(.filter)에서 자주 써요.', 'analogy': '삭제할 대상 번호표만 정확히 골라내기', 'python': '파이썬의 `!=`'}, 'async': {'label': 'async (비동기 함수 선언)', 'cat': 'HTTP/API', 'plain': '이 함수 안에서 `await`로 서버 응답을 기다릴 수 있다고 선언해요.', 'analogy': '진동벨을 사용할 수 있는 주문 전용 창구 표시', 'python': '`async def load_books():`'}, 'await': {'label': 'await (비동기 완료 대기)', 'cat': 'HTTP/API', 'plain': 'fetch()나 response.json()처럼 시간이 걸리는 작업이 끝날 때까지 잠시 기다려요.', 'analogy': '진동벨이 울릴 때까지 카운터 앞에서 잠깐 대기', 'python': "`res = await client.get('/books')`"}, 'fetch': {'label': 'fetch() (HTTP 요청)', 'cat': 'HTTP/API', 'plain': '페이지 새로고침 없이 브라우저가 백엔드(FastAPI) 서버에 HTTP 요청을 보내요.', 'analogy': '화면은 그대로 둔 채 주방(FastAPI)에 택배 주문 넣기', 'python': '`requests.get(url)` / `httpx.get(url)`'}, '.json()': {'label': '.json() (응답 JSON 파싱)', 'cat': 'HTTP/API', 'plain': '서버가 보낸 JSON 문자열 본문을 읽어 JS 객체·배열로 바꿔요. (204 빈 응답에서는 호출 금지!)', 'analogy': '도착한 택배 상자를 뜯어 내용물 꺼내기', 'python': '`response.json()` (JS는 `await` 필수)'}, 'JSON.stringify': {'label': 'JSON.stringify (직렬화)', 'cat': 'HTTP/API', 'plain': 'JS 객체를 전송 가능한 JSON 문자열로 변환해요. 값이 `undefined`인 속성은 자동 제외돼요.', 'analogy': '가구를 납작하게 분해해 택배 상자에 포장하기', 'python': '`json.dumps(data)`'}, 'JSON.parse': {'label': 'JSON.parse (역직렬화)', 'cat': 'HTTP/API', 'plain': 'JSON 문자열을 다시 점(`.`)으로 접근할 수 있는 JS 객체·배열로 복원해요.', 'analogy': '택배 상자를 뜯어 가구를 방 안에 조립하기', 'python': '`json.loads(text)`'}, '.map': {'label': '.map() (배열 변환 · 목록 렌더링)', 'cat': 'JS 기초', 'plain': '배열 항목을 하나씩 꺼내 새 값이나 JSX 태그 목록으로 바꿔 새 배열을 만들어요.', 'analogy': '컨베이어 벨트 위 책마다 카드 UI를 씌워 줄 세우기', 'python': '`[render(b) for b in books]`'}, '.filter': {'label': '.filter() (조건 걸러내기)', 'cat': 'JS 기초', 'plain': '조건이 참(true)인 항목만 남겨 새 배열을 만들어요. React 삭제·검색 구현의 핵심이에요.', 'analogy': '체에 걸러 원하는 조건의 항목만 남기기', 'python': "`[b for b in books if b['id'] != target]`"}, '.reduce': {'label': '.reduce() (누적 합계·집계)', 'cat': 'JS 기초', 'plain': '배열의 모든 항목을 하나의 값(총합, 평균, 카운트 객체 등)으로 모아 계산해요.', 'analogy': '영수증 항목을 하나씩 계산기에 더해 최종 합계 뽑기', 'python': "`sum(b['price'] for b in books)`"}, 'useState': {'label': 'useState (상태 훅)', 'cat': 'React 핵심', 'plain': '`[값, 값바꾸기함수]` 쌍을 만들어요. 상태 함수를 불러야 React가 화면(DOM)을 자동 갱신해요.', 'analogy': '숫자를 바꾸면 전광판(화면)까지 자동 갱신되는 스마트 메모판', 'python': '일반 변수와 달리 `setX(...)` 호출 시 화면이 다시 그려짐'}, 'useEffect': {'label': 'useEffect (부수 효과 훅)', 'cat': 'React 핵심', 'plain': '화면이 그려진 뒤 실행할 작업(FastAPI 조회, 타이머)을 등록해요. 두 번째 인자 `[]`가 실행 조건이에요.', 'analogy': '가게 문을 열자마자 실행하는 오픈 체크리스트', 'python': 'FastAPI `lifespan`처럼 컴포넌트 시작/변경 시 자동 실행'}, 'useRef': {'label': 'useRef (참조 상자 훅)', 'cat': 'React 핵심', 'plain': 'DOM 요소(입력창 포커스)를 직접 가리키거나, 값이 바뀌어도 화면을 다시 그리지 않을 데이터를 보관해요.', 'analogy': '화면 전광판과 연결되지 않은 개인 비밀 수첩 / 입력창 지시봉', 'python': '렌더링과 무관한 인스턴스 변수 (`self._timer_id`)'}, 'useMemo': {'label': 'useMemo (계산 결과 캐싱)', 'cat': 'React 핵심', 'plain': '무거운 필터·정렬 계산 결과를 기억해 두고, 지정한 의존성 값이 바뀔 때만 다시 계산해요.', 'analogy': '이미 계산한 합계를 포스트잇에 적어 두고 재료가 바뀔 때만 재계산', 'python': '`@functools.lru_cache`'}, 'key=': {'label': 'key={id} (목록 고유 식별자)', 'cat': 'React 핵심', 'plain': '`.map()`으로 목록을 그릴 때 React가 각 줄을 구분하도록 붙이는 고유 번호표예요.', 'analogy': '학생마다 붙이는 학번 (추가·삭제 시 누가 바뀌었는지 정확히 추적)', 'python': 'DB 테이블의 기본키(Primary Key `id`)'}, 'className=': {'label': 'className (JSX CSS 클래스)', 'cat': 'React 핵심', 'plain': 'JSX에서는 JS 예약어 `class`와 겹치므로 HTML의 `class` 대신 `className`을 써요.', 'analogy': '이름 충돌을 피하기 위해 바꾼 명찰 표기법', 'python': '예약어 충돌 회피(`class_`처럼 쓰는 것과 유사)'}, 'onClick': {'label': 'onClick (클릭 이벤트)', 'cat': 'React 핵심', 'plain': '버튼을 클릭할 때 실행할 함수를 연결해요. `onClick={handleClick}` 또는 `() => fn(id)` 형태로 써요.', 'analogy': '초인종을 누르면 연결된 함수가 실행되도록 배선하기', 'python': '콜백 함수 전달 (`on_click=handler`)'}, 'onChange': {'label': 'onChange (입력 감지 이벤트)', 'cat': 'React 핵심', 'plain': '사용자가 입력창에 글자를 칠 때마다 실행돼 `e.target.value`로 state를 동기화해요.', 'analogy': '키보드 한 글자 칠 때마다 메모판에 실시간 받아쓰기', 'python': '입력 변경 콜백 (`on_change(event)`)'}, 'onSubmit': {'label': 'onSubmit (폼 제출 이벤트)', 'cat': 'React 핵심', 'plain': '폼 제출 버튼 클릭이나 엔터 입력 시 실행돼요. 내부 첫 줄에 `e.preventDefault()`가 필수예요.', 'analogy': '신청서 제출 창구 접수 버튼', 'python': 'FastAPI 폼 전송의 프론트엔드 출발점'}, 'preventDefault': {'label': 'e.preventDefault() (새로고침 차단)', 'cat': 'React 핵심', 'plain': 'HTML `<form>`의 기본 동작(페이지 전체 새로고침)을 막아 SPA React 상태를 유지해요.', 'analogy': '자동 새로고침 스위치를 끄고 JS가 직접 처리하기', 'python': '브라우저 전용 개념 (MPA 기본 폼 이동 차단)'}, 'dangerouslySetInnerHTML': {'label': 'dangerouslySetInnerHTML (XSS 위험!)', 'cat': 'SOC 보안', 'plain': '문자열을 HTML 코드 그대로 DOM에 주입해요. 외부 로그·입력을 넣으면 XSS 취약점이 발생해요!', 'analogy': '신분 확인 없이 외부인이 건넨 실행 명령서를 그대로 실행하는 문', 'python': 'Jinja2 `| safe` 필터와 같은 위험 (원칙적 금지)'}, 'localStorage': {'label': 'localStorage (브라우저 저장소)', 'cat': 'SOC 보안', 'plain': '브라우저에 영구 저장되지만 JS로 누구나 읽을 수 있어요. JWT 인증 토큰 보관 시 XSS 탈취 위험(HIGH)!', 'analogy': '책상 위 잠금장치 없는 메모지 (스크립트 침투 시 즉시 노출)', 'python': '브라우저 `F12 -> Application` 탭에서 확인 가능'}, 'URLSearchParams': {'label': 'URLSearchParams (폼 인코딩)', 'cat': 'HTTP/API', 'plain': '객체를 `username=a%40b.com&password=...` 형식(`x-www-form-urlencoded`)으로 변환해요.', 'analogy': 'FastAPI OAuth2 로그인 양식에 맞춰 자동 기입', 'python': '`urllib.parse.urlencode({...})`'}, 'AbortController': {'label': 'AbortController (요청 취소기)', 'cat': 'HTTP/API', 'plain': '화면이 닫히거나 새 검색어가 입력될 때 진행 중이던 이전 `fetch` 요청을 깔끔하게 취소해요.', 'analogy': '이미 자리 뜬 손님의 이전 주방 주문을 즉시 취소하기', 'python': '`asyncio.Task.cancel()`'}, 'undefined': {'label': 'undefined (미정의 값)', 'cat': 'JS 기초', 'plain': '값이 아예 할당되지 않은 상태예요. `JSON.stringify()` 시 이 속성은 통째로 제외돼요.', 'analogy': '신청서에서 아예 비워 둔 칸 (포장할 때 누락됨)', 'python': '파이썬에는 없음 (`None`은 `null`에 대응)'}, 'null': {'label': 'null (의도적 빈 값)', 'cat': 'JS 기초', 'plain': "개발자가 '비어 있음'을 명시적으로 넣어 둔 값이에요. JSON에서도 `null`로 그대로 전송돼요.", 'analogy': "신청서에 '해당 없음'이라고 직접 적어 둔 칸", 'python': '파이썬의 `None`'}}

DICTIONARY_ITEMS: List[Dict[str, Any]] = [{'id': 'dict-01', 'num': '01', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': 'const 와 let 변수 선언', 'subtitle': '재할당 금지(const)를 기본으로, 바뀔 값만 let', 'analogy': 'const는 네임펜으로 적은 상자 이름표, let은 지우개 달린 연필 이름표예요. 구식 var는 방 전체에 퍼져 사고를 내므로 쓰지 않아요.', 'python': '파이썬은 키워드 없이 `x = 1`로 선언하고 상수 강제가 없지만, JS는 반드시 `const` 또는 `let`을 붙여야 해요.', 'basic': "const API_BASE = 'http://127.0.0.1:8000';\nlet retryCount = 0;\nretryCount = retryCount + 1;", 'bad': 'var count = 0;\nif (true) {\n  var count = 99; // 블록 밖의 count까지 덮어씀!\n}\nconsole.log(count); // 99 (의도치 않은 오염)', 'bad_why': '`var`는 중괄호(`{}`) 범위를 무시하고 함수 전체로 새어 나와, 같은 이름의 변수를 조용히 덮어쓰는 버그를 만들어요.', 'good': 'const maxRetry = 3;\nlet count = 0;\nif (true) {\n  const localCount = 99; // if 블록 안에서만 존재\n  console.log(localCount);\n}\nconsole.log(count); // 0 (안전하게 유지)', 'good_why': '기본은 모두 `const`로 선언하고, 재할당이 꼭 필요한 카운터 등만 `let`을 쓰면 의도치 않은 값 변조를 원천 차단해요.', 'soc': 'API 주소나 보안 설정 상수는 `const`로 고정해 런타임 중 실수로 덮어쓰이지 않게 관리하세요.', 'anim_id': 'anim-usestate'}, {'id': 'dict-02', 'num': '02', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': '화살표 함수 (=>) 와 객체 반환', 'subtitle': 'React 콜백과 map()에서 매 줄마다 등장하는 짧은 함수', 'analogy': '정식 요리책 대신 한 줄짜리 포스트잇 레시피(`재료 => 결과`)예요. 객체를 바로 돌려줄 땐 소괄호 `({...})`로 포장해야 해요.', 'python': "파이썬의 `lambda b: b['price'] * 0.9`와 1:1로 닮았지만, JS 화살표 함수는 여러 줄 `{ ... }`도 쓸 수 있어요.", 'basic': 'const add = (a, b) => a + b;\nconst greet = (name) => `${name}님, 안녕하세요`;\nconst makeCard = (b) => ({ id: b.id, title: b.title });', 'bad': '// 중괄호 {}를 함수 본문으로 착각해 undefined 반환!\nconst summaries = books.map((b) => { id: b.id, title: b.title });', 'bad_why': "화살표(`=>`) 바로 뒤에 `{`가 오면 JS는 '객체'가 아니라 '함수 코드 블록 시작'으로 해석해서 아무것도 반환하지(`undefined`) 않아요.", 'good': "// 소괄호 ()로 감싸 '객체 반환'임을 명확히 알림\nconst summaries = books.map((b) => ({\n  id: b.id,\n  title: b.title\n}));", 'good_why': '`({ ... })` 소괄호 한 쌍만 붙이면 return을 생략하면서도 깔끔하게 새 객체를 돌려줄 수 있어요.', 'soc': 'S1-P4 콘솔 실습의 `page.items.map((b) => ({ ... }))`처럼 백엔드 응답에서 화면에 필요한 최소 필드만 추려낼 때 필수예요.', 'anim_id': 'anim-list-key'}, {'id': 'dict-03', 'num': '03', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': '구조 분해 할당 ({ a, b }, [x, y])', 'subtitle': '객체나 props에서 필요한 칸만 쏙 뽑아 변수로 받기', 'analogy': '택배 상자 전체를 계속 들고 다니며 `box.title`, `box.price`라고 부르지 않고, 상자 열자마자 물건 2개만 책상에 꺼내 두는 거예요.', 'python': '배열 분해 `a, b = [1, 2]`는 파이썬과 같고, 객체 분해 `{ title, price } = book`은 파이썬 딕셔너리에서 키를 한 번에 꺼내는 편의 문법이에요.', 'basic': "const book = { id: 7, title: '파이썬 입문', price: 18000 };\nconst { title, price, memo = '없음' } = book;\nconst [first, second] = ['200', '204'];", 'bad': 'function BookCard(props) {\n  return (\n    <div>\n      <h3>{props.book.title}</h3>\n      <p>{props.book.price}원</p>\n      <button onClick={() => props.onDelete(props.book.id)}>삭제</button>\n    </div>\n  );\n}', 'bad_why': '`props.book.`을 매 줄 반복하면 코드가 지저분해지고, 이 컴포넌트가 부모에게 어떤 값을 기대하는지 첫 줄만 봐선 파악하기 어려워요.', 'good': 'function BookCard({ book, onDelete }) {\n  const { id, title, price } = book;\n  return (\n    <div>\n      <h3>{title}</h3>\n      <p>{price}원</p>\n      <button onClick={() => onDelete(id)}>삭제</button>\n    </div>\n  );\n}', 'good_why': "매개변수 자리에서 `{ book, onDelete }`로 바로 꺼내면 첫 줄이 곧 '이 부품의 입력 명세서' 역할을 해요.", 'soc': '로그 객체에서 필요한 필드(`{ src_ip, http_status, signature }`)만 명시적으로 뽑아 쓰면 민감 필드 실수 노출을 줄여요.', 'anim_id': 'anim-list-key'}, {'id': 'dict-04', 'num': '04', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': '스프레드 연산자 (...)', 'subtitle': '원본을 망가뜨리지 않고 새 배열·객체 복사하기 (불변성)', 'analogy': '기존 장바구니를 그대로 두고, 새 장바구니에 기존 물건을 쫙 펼친(`...`) 다음 새 물건 하나를 추가하는 방식이에요.', 'python': "파이썬의 `[*books, new_book]`(리스트 언패킹)과 `{**user, 'role': 'admin'}`(딕셔너리 언패킹)과 완전히 같아요.", 'basic': 'const nextBooks = [...books, newBook];\nconst updatedBook = { ...book, price: 20000 };', 'bad': '// 원본 배열에 직접 push -> React가 변경을 감지 못함!\nbooks.push(newBook);\nsetBooks(books);', 'bad_why': 'React는 배열의 메모리 주소(참조)가 바뀌었는지만 비교해요. `push()`는 같은 주소라 화면이 전혀 갱신되지 않아요.', 'good': '// 새 배열을 만들어 전달 -> React가 즉시 재렌더링!\nsetBooks([...books, newBook]);', 'good_why': '`[...books, newBook]`은 완전히 새로운 배열을 만들어 넘기므로 React가 100% 변화를 감지하고 화면을 다시 그려요.', 'soc': "보안 설정 객체나 요청 헤더를 합칠 때 `{ 'Content-Type': 'application/json', ...customHeaders }`처럼 원본 오염 없이 안전하게 확장해요.", 'anim_id': 'anim-usestate'}, {'id': 'dict-05', 'num': '05', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': '배열 3대 메서드 (.map / .filter / .reduce)', 'subtitle': '변환(map) · 삭제/검색(filter) · 합계(reduce)', 'analogy': '`map`은 모양 바꾸기 컨베이어, `filter`는 조건에 맞는 것만 거르는 체, `reduce`는 영수증 총합을 뽑는 계산기예요.', 'python': '`map`은 `[f(x) for x in a]`, `filter`는 `[x for x in a if cond]`, `reduce`는 `sum(...)`과 같아요.', 'basic': 'const titles = books.map((b) => b.title);\nconst cheap = books.filter((b) => b.price <= 20000);\nconst total = books.reduce((sum, b) => sum + b.price, 0);', 'bad': '// for문으로 빈 배열에 push하거나, reduce 초기값(0) 생략!\nconst total = books.reduce((sum, b) => sum + b.price); // 빈 배열이면 TypeError!', 'bad_why': '`reduce()`에 초기값 `0`을 안 주면 배열이 비었을 때(`[]`) 즉시 런타임 에러가 터지고, 객체+숫자 계산이 망가져요.', 'good': '// 체이닝으로 읽기 쉽게 연결 + reduce 초기값 0 명시\nconst availableTotal = books\n  .filter((b) => b.available)\n  .reduce((sum, b) => sum + b.price, 0);', 'good_why': '원본 배열을 건드리지 않고, 빈 배열이어도 안전하게 `0`을 돌려주며, React JSX 안에서 바로 조합해 쓸 수 있어요.', 'soc': "관제 대시보드에서 SEV1 경보만 거를 때 `.filter((a) => a.severity === 'SEV1')`, 심각도별 건수를 셀 때 `.reduce()`를 써요.", 'anim_id': 'anim-list-key'}, {'id': 'dict-06', 'num': '06', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': '옵셔널 체이닝 (?.) 과 널 병합 (??)', 'subtitle': '백엔드 응답에 빈 필드가 와도 화면이 하얗게 죽지 않게 방어', 'analogy': "`?.`는 '저자 서랍이 비어 있으면 에러 내지 말고 멈춰', `??`는 '진짜 비었으면 대신 저자 미상이라고 적어'라는 안전벨트예요.", 'python': "`book.get('author', {}).get('name') or '저자 미상'` (단, `??`는 `0`과 `''`을 유효한 값으로 지켜줘요).", 'basic': "const authorName = book.author?.name ?? '저자 미상';\nconst stock = book.stock ?? 0;", 'bad': "// author가 null이면 화면 전체 크래시! || 는 0원도 '무료'로 오판!\nconst authorName = book.author.name;\nconst priceText = book.price || '가격 미정'; // price가 0이면 '가격 미정' 출력!", 'bad_why': 'FastAPI 응답에 선택 필드(`author`)가 `null`이면 `TypeError`로 앱 전체가 멈추고, `||` 연산자는 숫자 `0`도 거짓으로 취급해 버려요.', 'good': "const authorName = book.author?.name ?? '저자 미상';\nconst priceText = book.price ?? '가격 미정'; // 0은 그대로 0 유지!", 'good_why': '`?.`로 크래시를 막고, `??`로 오직 `null`/`undefined`일 때만 기본값을 채워 숫자 `0`이나 빈 문자열을 정확히 지켜요.', 'soc': '로그 필드(`http?.status`, `alert?.signature`)는 이벤트 종류마다 비어 있을 수 있으므로 관제 화면에서 `?.`와 `??`는 필수 방어습관이에요.', 'anim_id': 'anim-json-patch'}, {'id': 'dict-07', 'num': '07', 'part': 'js', 'part_label': 'Part 1 · 모던 JS', 'title': 'async / await 와 try-catch-finally', 'subtitle': 'FastAPI 응답을 기다리고 실패·마무리까지 안전하게 처리', 'analogy': '카페 진동벨(`await`)을 기다리다가, 재료가 떨어졌으면(`catch`) 손님께 안내하고, 성공이든 실패든 진동벨을 반납(`finally`)해요.', 'python': '파이썬의 `async def` / `await` + `try / except / finally` 구조와 문법 이름만 빼면 100% 같아요.', 'basic': "async function loadBooks() {\n  try {\n    const res = await fetch('/books');\n    return await res.json();\n  } catch (err) {\n    console.error(err.message);\n  }\n}", 'bad': "// await 누락 -> Promise 객체가 그대로 들어감 + 에러 처리 없음\nfunction loadBooks() {\n  const res = fetch('/books');\n  setBooks(res.items); // undefined!\n}", 'bad_why': "`await`를 빼먹으면 실제 데이터가 아니라 '아직 안 온 약속(Promise)' 객체를 읽게 되고, 네트워크 장애 시 로딩 화면이 영원히 멈춰요.", 'good': "async function loadBooks() {\n  setLoading(true);\n  try {\n    const res = await fetch('/books?limit=20');\n    if (!res.ok) throw new Error(`HTTP ${res.status}`);\n    const data = await res.json();\n    setBooks(data.items ?? []);\n  } catch (err) {\n    setError(err.message);\n  } finally {\n    setLoading(false); // 성공이든 실패든 로딩 종료 보장\n  }\n}", 'good_why': '`try`로 정상 흐름, `catch`로 네트워크·HTTP 오류 안내, `finally`로 로딩 상태 해제를 100% 보장해요.', 'soc': '에러 메시지를 화면에 띄울 때 내부 스택 트레이스나 민감한 서버 주소는 숨기고, 사용자용 안전한 안내 문구만 표시하세요.', 'anim_id': 'anim-useeffect'}, {'id': 'dict-08', 'num': '08', 'part': 'jsx', 'part_label': 'Part 2 · JSX & 컴포넌트', 'title': '함수형 컴포넌트 (PascalCase)', 'subtitle': '화면을 레고 블록처럼 쪼개는 대문자 함수', 'analogy': "웹 페이지 전체를 한 파일에 몰아넣지 않고, '헤더 블록', '도서 카드 블록', '검색창 블록'으로 조립 가능한 레고 부품을 만드는 거예요.", 'python': '파이썬 함수 `def book_card():`와 같지만, React 컴포넌트 이름은 **반드시 대문자(PascalCase)**로 시작해야 태그(`<BookCard />`)로 인식돼요.', 'basic': 'export default function StatusBadge({ level }) {\n  return <span className="badge">{level}</span>;\n}', 'bad': '// 소문자 시작(React가 HTML 태그로 착각!) + 한 컴포넌트에 모든 기능 몰아넣기\nexport default function bookCard() {\n  return <div>...500줄짜리 로그인+목록+대시보드 전부 섞임...</div>;\n}', 'bad_why': '소문자로 시작하면 React가 `<bookCard />`를 알 수 없는 HTML 태그로 취급해 아예 실행하지 않고, 거대한 파일은 수정할 때마다 버그가 터져요.', 'good': '// 대문자 시작 + 단일 책임(카드 1장 표시만 담당)\nexport default function BookCard({ book, onDelete }) {\n  return (\n    <article className="book-card">\n      <h3>{book.title}</h3>\n      <button onClick={() => onDelete(book.id)}>삭제</button>\n    </article>\n  );\n}', 'good_why': "대문자 이름으로 명확히 컴포넌트를 선언하고 '한 부품 = 한 역할'로 쪼개면 재사용과 디버깅이 훨씬 쉬워져요.", 'soc': '권한이 필요한 관리자 전용 버튼이나 경보 상세 패널을 별도 컴포넌트로 분리하면 인가(역할별 UI) 점검이 깔끔해져요.', 'anim_id': 'anim-list-key'}, {'id': 'dict-09', 'num': '09', 'part': 'jsx', 'part_label': 'Part 2 · JSX & 컴포넌트', 'title': 'JSX 핵심 규칙 (단일 루트 · className · {})', 'subtitle': 'JS 안에서 HTML처럼 쓰되 꼭 지켜야 할 3가지 문법', 'analogy': 'HTML 설계도 안에 `{변수}` 구멍을 뚫어 JS 데이터를 꽂아 넣는 문법이에요. 모든 태그는 하나의 상자(또는 투명 봉투 `<>...</>`)에 담아 반환해요.', 'python': 'Jinja2 템플릿(`{{ title }}`)과 비슷하지만, JSX는 중괄호 한 쌍(`{title}`)을 쓰고 빈 태그도 `<input />`처럼 닫아야 해요.', 'basic': 'return (\n  <>\n    <h2 className="title">{book.title}</h2>\n    <input type="text" readOnly value={book.price} />\n  </>\n);', 'bad': 'return (\n  <h2 class="title">{book.title}</h2>\n  <p>{book.price}원</p>\n  <input type="text">\n); // 오류 3관왕: 루트 2개, class 사용, input 미닫힘!', 'bad_why': 'JSX는 내부적으로 함수 호출(`createElement`)로 변환되므로 최상위 요소가 2개이거나 태그를 닫지 않으면 빌드 자체가 실패해요.', 'good': 'return (\n  <>\n    <h2 className="title">{book.title}</h2>\n    <p>{book.price.toLocaleString()}원</p>\n    <input type="text" />\n  </>\n);', 'good_why': '불필요한 `<div>` 대신 투명 묶음 Fragment(`<>...</>`)로 감싸고, `className`과 자기 닫힘(`<input />`)을 지켜 깔끔한 DOM을 만들어요.', 'soc': 'JSX의 `{변수}`는 자동으로 HTML 특수문자를 이스케이프해 주어 기본적인 XSS 공격을 막아 주는 든든한 방패예요.', 'anim_id': 'anim-soc-xss'}, {'id': 'dict-10', 'num': '10', 'part': 'jsx', 'part_label': 'Part 2 · JSX & 컴포넌트', 'title': 'Props 전달과 단방향 데이터 흐름', 'subtitle': '부모가 자식에게 주는 읽기 전용 재료 상자', 'analogy': "부모가 자식에게 건네는 '읽기 전용 택배'예요. 자식이 임의로 뜯어고치지 않고, 변경이 필요하면 부모가 함께 준 '연락 버튼(콜백 함수)'을 눌러요.", 'python': "파이썬 함수에 인자를 넘기는 것(`BookCard(title='입문', on_delete=fn)`)과 똑같아요.", 'basic': '// 부모: <AlertRow alert={item} onAck={handleAck} />\nfunction AlertRow({ alert, onAck }) {\n  return <button onClick={() => onAck(alert.id)}>{alert.signature}</button>;\n}', 'bad': "// 자식이 부모에게 받은 props를 직접 수정! (React 절대 금기)\nfunction BookCard({ book }) {\n  book.title = '[수정됨] ' + book.title; // 예측 불가능한 버그 유발!\n  return <h3>{book.title}</h3>;\n}", 'bad_why': 'props는 읽기 전용(Read-Only)이에요. 자식이 직접 수정하면 데이터가 어디서 바뀌었는지 추적할 수 없고 화면 동기화가 꼬여요.', 'good': '// 자식은 읽기만 하고, 수정 요청은 부모의 콜백(onRename)으로 올림\nfunction BookCard({ book, onRename }) {\n  return (\n    <div>\n      <h3>{book.title}</h3>\n      <button onClick={() => onRename(book.id)}>제목 수정</button>\n    </div>\n  );\n}', 'good_why': '데이터는 위→아래(props), 변경 요청은 아래→위(콜백)로 흐르면 프로젝트가 커져도 데이터 출처를 1초 만에 추적할 수 있어요.', 'soc': '권한 상태(`user.role`)를 자식 컴포넌트가 임의로 바꾸지 못하게 단방향 흐름을 지키고, 최종 권한 검증은 항상 FastAPI 백엔드에서 수행하세요.', 'anim_id': 'anim-usestate'}, {'id': 'dict-11', 'num': '11', 'part': 'jsx', 'part_label': 'Part 2 · JSX & 컴포넌트', 'title': '조건부 렌더링 (&& · 삼항 ? : · 조기 return)', 'subtitle': '로딩 중 · 에러 · 빈 목록 · 로그인 여부에 따라 화면 바꾸기', 'analogy': "가게 문 앞에 상황에 따라 '준비 중', '재료 소진', '영업 중' 팻말을 자동으로 바꿔 거는 거예요.", 'python': '삼항 연산자는 파이썬의 `A if cond else B`, 조기 return은 `if loading: return ...`과 똑같아요.', 'basic': 'if (loading) return <p>불러오는 중...</p>;\nreturn (\n  <div>\n    {error && <p className="err">{error}</p>}\n    {books.length === 0 ? <p>도서가 없습니다.</p> : <BookTable books={books} />}\n  </div>\n);', 'bad': "// 숫자 0과 && 를 쓰면 화면에 뜬금없이 숫자 '0'이 출력됨!\n<div>\n  {books.length && <BookTable books={books} />}\n</div>", 'bad_why': 'JS에서 `0 && <Comp />`의 결과는 `false`가 아니라 숫자 `0`이에요. React는 `false`는 숨기지만 숫자 `0`은 화면에 그대로 그려 버려요!', 'good': '// 반드시 불리언(true/false) 비교식으로 작성!\n<div>\n  {books.length > 0 && <BookTable books={books} />}\n</div>', 'good_why': '`books.length > 0`으로 명확히 참/거짓을 만들면 도서가 0권일 때 엉뚱한 숫자 `0`이 화면에 찍히는 실수를 완전히 막아줘요.', 'soc': '로그인 여부에 따라 관리자 메뉴를 숨기는 조건부 렌더링은 UX 편의용일 뿐, 보안 통제는 반드시 백엔드 API의 `401`/`403` 인가 검사로 해야 해요.', 'anim_id': 'anim-useeffect'}, {'id': 'dict-12', 'num': '12', 'part': 'jsx', 'part_label': 'Part 2 · JSX & 컴포넌트', 'title': '목록 렌더링 (.map) 과 고유 key 속성', 'subtitle': '배열 데이터를 반복해 카드·테이블 행을 그리는 핵심 패턴', 'analogy': '교실 학생들에게 학번(`key={book.id}`)을 붙여 두는 거예요. 1번 학생이 전학 가도 나머지 학생의 책상(입력값)이 밀리지 않아요.', 'python': '파이썬의 `for book in books:` 반복문을 JSX 안에서는 표현식인 `books.map((book) => ...)`로 적어요.', 'basic': '<ul>\n  {books.map((book) => (\n    <li key={book.id}>{book.title}</li>\n  ))}\n</ul>', 'bad': '// key 누락 또는 배열 순서(index)를 key로 사용!\n<ul>\n  {books.map((book, index) => (\n    <li key={index}>\n      {book.title} <input placeholder="메모" />\n    </li>\n  ))}\n</ul>', 'bad_why': '맨 앞 도서를 삭제하면 뒷줄들의 `index`가 1씩 당겨져서, React가 다른 책에 적어 둔 입력창 메모를 엉뚱한 책에 붙여 버리는 버그가 나요.', 'good': '// DB에서 받은 절대 안 바뀌는 고유 ID(book.id)를 key로 사용!\n<ul>\n  {books.map((book) => (\n    <li key={book.id}>\n      {book.title} <input placeholder="메모" />\n    </li>\n  ))}\n</ul>', 'good_why': '항목 고유의 `book.id`를 `key`로 주면 삭제·정렬·추가가 일어나도 React가 정확히 바뀐 줄만 찾아 DOM을 안전하게 갱신해요.', 'soc': '관제 경보 테이블에서 실시간으로 새 경보가 맨 위에 쌓일 때 `index`를 key로 쓰면 분석가가 체크해 둔 경보 선택이 한 칸씩 밀리는 치명적 UX 사고가 나요.', 'anim_id': 'anim-list-key'}, {'id': 'dict-13', 'num': '13', 'part': 'state', 'part_label': 'Part 3 · State & 이벤트', 'title': 'useState 기본과 선언적 렌더링', 'subtitle': '데이터(상태)만 바꾸면 화면(DOM)은 React가 자동 동기화', 'analogy': '일반 변수는 방 구석 메모지라 고쳐 써도 전광판이 안 바뀌지만, `useState`는 전광판에 직결된 리모컨이라 바꾸는 순간 화면이 자동 갱신돼요.', 'python': '파이썬 `count = 0`과 다르게 `const [count, setCount] = useState(0)`으로 값과 변경 함수를 쌍으로 받아요.', 'basic': "const [books, setBooks] = useState([]);\nconst [query, setQuery] = useState('');", 'bad': '// 일반 let 변수를 바꿔도 화면은 절대 다시 그려지지 않음!\nfunction Counter() {\n  let count = 0;\n  return <button onClick={() => { count += 1; }}>{count}</button>;\n}', 'bad_why': '일반 변수를 아무리 바꿔도 React는 재렌더링 신호를 받지 못하므로 브라우저 화면에는 평생 `0`만 떠 있어요.', 'good': 'function Counter() {\n  const [count, setCount] = useState(0);\n  return (\n    <button onClick={() => setCount((prev) => prev + 1)}>\n      조회 횟수: {count}\n    </button>\n  );\n}', 'good_why': '`setCount`를 호출하면 React가 새 값으로 컴포넌트를 다시 실행해 바뀐 부분만 DOM에 깔끔하게 반영해요.', 'soc': "로그인 토큰이나 민감한 비밀번호를 불필요하게 전역 state나 URL에 오래 남겨 두지 말고, 제출 직후 입력 state를 비워(`setPassword('')`) 주세요.", 'anim_id': 'anim-usestate'}, {'id': 'dict-14', 'num': '14', 'part': 'state', 'part_label': 'Part 3 · State & 이벤트', 'title': '배열·객체 상태의 추가 · 수정 · 삭제 패턴', 'subtitle': 'CRUD 화면의 90%를 차지하는 3줄 공식', 'analogy': '도서 목록 판을 고칠 때 기존 판에 낙서하지 않고, 추가(`...`), 수정(`.map`), 삭제(`.filter`)로 새 판을 갈아 끼우는 거예요.', 'python': '추가 `[*a, x]`, 수정 `[new if b.id==id else b for b in a]`, 삭제 `[b for b in a if b.id!=id]`와 100% 대응해요.', 'basic': '// 추가: setBooks((prev) => [newBook, ...prev]);\n// 수정: setBooks((prev) => prev.map((b) => (b.id === id ? { ...b, price: 20000 } : b)));\n// 삭제: setBooks((prev) => prev.filter((b) => b.id !== id));', 'bad': '// splice / 직접 대입으로 기존 state를 망가뜨림!\nconst idx = books.findIndex((b) => b.id === targetId);\nbooks.splice(idx, 1);\nsetBooks(books); // 주소가 같아 화면 안 바뀜!', 'bad_why': '`splice()`, `push()`, `sort()`는 원본 배열을 직접 훼손해 React가 상태 변화를 감지하지 못하거나 예상치 못한 사이드 이펙트를 내요.', 'good': '// 항상 새 배열을 반환하는 filter / map / 스프레드 사용\nconst handleDelete = (targetId) => {\n  setBooks((prev) => prev.filter((b) => b.id !== targetId));\n};', 'good_why': '`filter`, `map`, `[...prev, item]`은 항상 새로운 배열을 반환하므로 React 렌더링 규칙을 완벽하게 지켜요.', 'soc': '도서 삭제나 경보 처리(트리아지) 시 먼저 FastAPI 응답 성공(`200`/`204`)을 확인한 뒤 상태를 갱신해야 화면과 DB가 어긋나지 않아요.', 'anim_id': 'anim-204'}, {'id': 'dict-15', 'num': '15', 'part': 'state', 'part_label': 'Part 3 · State & 이벤트', 'title': '함수형 상태 업데이트 (prev => ...)', 'subtitle': '이전 값을 기반으로 바꿀 때 상태 꼬임(배치) 방지', 'analogy': "은행 창구에서 '내 잔액 1만 원에 +1천 원 해 줘'를 두 번 외치는 대신, '방금 갱신된 최신 잔액에서 +1천 원 해 줘'라고 요청하는 거예요.", 'python': '여러 스레드가 동시에 숫자를 올릴 때 최신 값을 읽어 증가시키는 안전한 패턴과 같아요.', 'basic': 'setTotal((prev) => prev + 1);\nsetBooks((prev) => prev.filter((b) => b.id !== deletedId));', 'bad': '// 같은 클릭 안에서 3번 올려도 React 배치 처리로 +1만 됨!\nconst addThree = () => {\n  setCount(count + 1);\n  setCount(count + 1);\n  setCount(count + 1);\n};', 'bad_why': 'React는 성능을 위해 한 이벤트 안의 `setState`를 묶어(Batch) 처리해요. 세 줄 모두 똑같은 옛날 `count`를 보기 때문에 결국 +1만 반영돼요.', 'good': '// 최신 값(prev)을 받아 순차적으로 계산 -> 정확히 +3!\nconst addThree = () => {\n  setCount((prev) => prev + 1);\n  setCount((prev) => prev + 1);\n  setCount((prev) => prev + 1);\n};', 'good_why': '비동기 `fetch` 응답 뒤나 연속 업데이트에서도 언제나 가장 최신 상태(`prev`)를 보장받아 데이터 유실을 막아요.', 'soc': '관제 대시보드에서 실시간 경보가 짧은 시간에 여러 건 쏟아질 때 `setAlerts((prev) => [newAlert, ...prev])`를 써야 경보 누락을 막아요.', 'anim_id': 'anim-usestate'}, {'id': 'dict-16', 'num': '16', 'part': 'state', 'part_label': 'Part 3 · State & 이벤트', 'title': '이벤트 핸들러 (onClick · 인자 전달 주의)', 'subtitle': "함수를 '실행'하지 말고 '전달'해야 하는 결정적 차이", 'analogy': "초인종에 '누르면 울릴 벨'을 연결해야지(`() => deleteBook(7)`), 배선하자마자 벨을 눌러 버리면(`deleteBook(7)`) 문 열자마자 난리가 나요.", 'python': '파이썬에서 `btn.on_click(handler)`처럼 괄호 없이 함수 자체를 넘기는 것과 같아요.', 'basic': '<button onClick={handleRefresh}>새로고침</button>\n<button onClick={() => handleDelete(book.id)}>삭제</button>', 'bad': '// 괄호 ()를 바로 붙여 렌더링되자마자 모든 책이 자동 삭제됨!\n<button onClick={handleDelete(book.id)}>삭제</button>', 'bad_why': '`handleDelete(book.id)`는 클릭을 기다리지 않고 **화면을 그리는 순간 즉시 실행**돼요! 삭제 API가 화면 열자마자 발사되는 최악의 버그예요.', 'good': "// 화살표 함수로 감싸 '클릭했을 때만' 실행되도록 예약!\n<button onClick={() => handleDelete(book.id)}>삭제</button>", 'good_why': "`() => handleDelete(book.id)`는 '클릭 시 실행할 함수'를 넘겨주므로 사용자가 진짜 버튼을 누를 때만 안전하게 실행돼요.", 'soc': '임시 차단(`iptables`)이나 삭제 같은 파괴적 동작 버튼은 반드시 화살표 함수로 감싸고, 실행 전 확인 창(가드레일)을 두세요.', 'anim_id': 'anim-204'}, {'id': 'dict-17', 'num': '17', 'part': 'state', 'part_label': 'Part 3 · State & 이벤트', 'title': '제어 폼 입력 (value + onChange) & preventDefault', 'subtitle': 'React가 입력값을 완벽히 장악하고 새로고침 없이 전송하기', 'analogy': '입력창의 글자를 브라우저가 따로 쥐고 있지 않고, 한 글자 칠 때마다 React 메모판(`state`)과 실시간 동기화해 제출 버튼에 바로 넘기는 거예요.', 'python': 'FastAPI `POST` 요청에 실을 JSON 딕셔너리 재료를 실시간으로 검증·준비하는 단계예요.', 'basic': '<form onSubmit={handleSubmit}>\n  <input value={title} onChange={(e) => setTitle(e.target.value)} />\n  <button type="submit">등록</button>\n</form>', 'bad': "// e.preventDefault() 누락 + value만 있고 onChange 없음!\nconst handleSubmit = () => {\n  fetch('/books', { method: 'POST', body: JSON.stringify({ title }) });\n};\n// 결과: 버튼 누르자마자 페이지 전체 새로고침 -> 입력값 증발 & 요청 취소!", 'bad_why': 'HTML `<form>`은 제출 시 기본적으로 페이지를 새로고침(MPA)해요. 또 `value={title}`만 두고 `onChange`를 빼면 키보드를 쳐도 글자가 안 써져요.', 'good': "const handleSubmit = async (e) => {\n  e.preventDefault(); // SPA 새로고침 차단!\n  if (!title.trim()) return;\n  await createBook({ title: title.trim() });\n  setTitle(''); // 등록 후 입력창 깔끔하게 비우기\n};", 'good_why': '`e.preventDefault()`로 SPA 화면을 지키고, 공백 검증과 전송 후 입력창 초기화까지 일관되게 제어할 수 있어요.', 'soc': '프론트엔드에서 빈 값·길이 검증을 먼저 해 주면 UX가 좋아지지만, 악의적 요청은 우회 가능하므로 FastAPI Pydantic 검증이 최종 방어선이에요.', 'anim_id': 'anim-form'}, {'id': 'dict-18', 'num': '18', 'part': 'hooks', 'part_label': 'Part 4 · Hooks & 생명주기', 'title': 'useEffect 와 의존성 배열 ([], [dep])', 'subtitle': '화면이 열릴 때 FastAPI에서 데이터를 자동으로 불러오는 훅', 'analogy': "가게 문을 열자마자 실행하는 '자동 오픈 루틴'이에요. 끝의 `[]`는 '하루 딱 1번만 해라', `[query]`는 '검색어가 바뀔 때마다 다시 해라'는 조건표예요.", 'python': 'FastAPI 앱 시작 시 실행되는 `lifespan`처럼, 컴포넌트가 화면에 올라올 때(마운트) 실행돼요.', 'basic': 'useEffect(() => {\n  loadBooks();\n}, []); // 빈 배열 = 처음 1번만 실행', 'bad': "// 의존성 배열([]) 생략 + 안에서 setBooks 호출 -> 무한 API 폭주!\nuseEffect(() => {\n  fetch('/books').then((r) => r.json()).then((d) => setBooks(d.items));\n});", 'bad_why': '배열을 빼먹으면 [렌더링 → fetch → setBooks → 재렌더링 → fetch ...] 무한 루프가 터져 1초에 수십 번씩 백엔드 서버를 때려요!', 'good': '// 1) 최초 1회만 조회할 땐 빈 배열 []\n// 2) 검색어(query)가 바뀔 때만 재조회할 땐 [query]\nuseEffect(() => {\n  loadBooks(query);\n}, [query]);', 'good_why': '의존성 배열을 정확히 명시하면 꼭 필요한 순간에만 FastAPI API를 호출해 서버 부하와 화면 깜빡임을 막아줘요.', 'soc': '의존성 배열이 빠진 `useEffect`는 의도치 않은 **자체 DDoS(API 폭주)**를 일으켜 관제 시스템의 비정상 트래픽 경보를 울릴 수 있어요!', 'anim_id': 'anim-useeffect'}, {'id': 'dict-19', 'num': '19', 'part': 'hooks', 'part_label': 'Part 4 · Hooks & 생명주기', 'title': 'useEffect 클린업 함수 (타이머·요청 취소)', 'subtitle': '화면을 떠날 때 뒤처리(return () => ...)로 메모리 누수 막기', 'analogy': '방을 나갈 때 켜 둔 선풍기(`setInterval`)나 주문해 둔 배달(`AbortController`)을 깔끔하게 끄고 나가는 뒷정리예요.', 'python': '파이썬의 `with` 문이 끝날 때 자동으로 파일을 닫아 주는 `__exit__` 정리와 같아요.', 'basic': 'useEffect(() => {\n  const timer = setInterval(fetchAlerts, 5000);\n  return () => clearInterval(timer); // 화면 닫힐 때 타이머 정리\n}, []);', 'bad': '// clearInterval 없이 페이지 이동 반복 -> 타이머가 2배, 4배로 증식!\nuseEffect(() => {\n  setInterval(fetchAlerts, 5000);\n}, []);', 'bad_why': '대시보드 탭을 5번 왔다 갔다 하면 5초마다 API를 5번씩 중복 호출하는 좀비 타이머가 브라우저 메모리에 계속 쌓여요.', 'good': "useEffect(() => {\n  const controller = new AbortController();\n  fetch('/alerts', { signal: controller.signal })\n    .then((r) => r.json())\n    .then((d) => setAlerts(d.items ?? []))\n    .catch((e) => { if (e.name !== 'AbortError') setError(e.message); });\n  return () => controller.abort(); // 이동/재검색 시 이전 요청 취소\n}, []);", 'good_why': '`return () => ...` 클린업 함수로 타이머를 끄고 늦게 온 이전 응답(경쟁 조건)까지 취소해 깔끔한 상태를 유지해요.', 'soc': '5초 폴링 관제 대시보드에서 클린업을 빠뜨리면 브라우저 탭 하나가 백엔드 로그 조회 부하를 기하급수적으로 키울 수 있어요.', 'anim_id': 'anim-useeffect'}, {'id': 'dict-20', 'num': '20', 'part': 'hooks', 'part_label': 'Part 4 · Hooks & 생명주기', 'title': 'useRef (DOM 포커스 & 리렌더링 없는 보관함)', 'subtitle': '입력창 커서 이동이나 타이머 ID 저장에 쓰는 조용한 상자', 'analogy': '`useState`가 바꿀 때마다 화면을 다시 그리는 전광판이라면, `useRef`는 조용히 값만 적어 두거나 특정 입력창을 콕 집는 지시봉이에요.', 'python': '화면을 다시 그리지 않고 객체 내부에 조용히 저장해 두는 인스턴스 변수(`self.timer_id`)예요.', 'basic': 'const inputRef = useRef(null);\n// 클릭 시 검색창에 커서 자동 이동: inputRef.current?.focus();\n<input ref={inputRef} placeholder="도서 검색" />', 'bad': "// React 안에서 document.getElementById로 DOM을 직접 뒤짐!\nconst el = document.getElementById('search-input');\nel.focus(); // 같은 컴포넌트가 2개 있으면 충돌!", 'bad_why': '컴포넌트가 여러 개 재사용될 때 전역 `id`가 겹치고, React가 관리하는 DOM 생명주기와 어긋나 `null` 에러가 나기 쉬워요.', 'good': 'function SearchBar() {\n  const inputRef = useRef(null);\n  return (\n    <div>\n      <input ref={inputRef} placeholder="제목 검색" />\n      <button onClick={() => inputRef.current?.focus()}>검색창 이동</button>\n    </div>\n  );\n}', 'good_why': '`useRef`는 해당 컴포넌트 인스턴스만의 DOM 요소를 안전하게 가리키고, `.current?.focus()`로 깔끔하게 제어해요.', 'soc': '`useRef`로 DOM을 잡았더라도 `.current.innerHTML = userInput`처럼 직접 HTML을 꽂아 넣으면 XSS 취약점이 되니 주의하세요.', 'anim_id': 'anim-form'}, {'id': 'dict-21', 'num': '21', 'part': 'hooks', 'part_label': 'Part 4 · Hooks & 생명주기', 'title': '커스텀 훅 (useBooks 등 로직 재사용)', 'subtitle': '여러 화면에서 반복되는 API 조회·로딩·에러 코드를 하나로 묶기', 'analogy': '매장마다 똑같은 커피 레시피를 새로 적지 않고, `useBooks()`라는 원두 캡슐을 만들어 필요한 페이지에 꽂아 쓰는 거예요.', 'python': '여러 라우터에서 공통 로직을 별도 헬퍼 함수/의존성(`Depends`)으로 빼서 재사용하는 것과 같아요.', 'basic': 'function useBooks(limit = 20) {\n  const [books, setBooks] = useState([]);\n  const [loading, setLoading] = useState(true);\n  // useEffect로 조회 후 { books, loading, setBooks } 반환\n  return { books, loading, setBooks };\n}', 'bad': '// 도서 목록, 대여 화면, 통계 화면 3곳에 똑같은 fetch+loading+error 30줄 복붙!\n// API 경로가 바뀌면 3개 파일을 다 찾아 고쳐야 함', 'bad_why': '같은 통신·에러 처리 코드가 여러 페이지에 흩어지면, 인증 헤더 추가나 401 만료 처리를 한 곳에서 빠뜨리는 실수가 생겨요.', 'good': '// src/hooks/useBooks.js 로 분리 (이름은 반드시 use로 시작!)\nexport function useBooks(limit = 20) {\n  const [books, setBooks] = useState([]);\n  const [loading, setLoading] = useState(true);\n  const [error, setError] = useState(null);\n  useEffect(() => { /* fetch 로직 1곳에서 통합 관리 */ }, [limit]);\n  return { books, loading, error, setBooks };\n}', 'good_why': "이름을 `use...`로 시작해 훅으로 분리하면 화면 컴포넌트는 '보여주기'에만 집중하고 통신 로직은 한 곳에서 관리돼요.", 'soc': '인증 토큰 첨부나 `401` 세션 만료 자동 로그아웃 로직을 공통 API 클라이언트/훅 한 곳에 모아두면 보안 통제 누락을 막아요.', 'anim_id': 'anim-useeffect'}, {'id': 'dict-22', 'num': '22', 'part': 'hooks', 'part_label': 'Part 4 · Hooks & 생명주기', 'title': '파생 상태와 useMemo (중복 state 금지)', 'subtitle': '기존 state로 계산할 수 있는 값은 새 useState로 만들지 않기', 'analogy': '장바구니 목록(`books`)만 있으면 총 권수(`books.length`)와 검색 결과는 바로 계산돼요. 굳이 별도 메모판을 하나 더 만들면 둘이 어긋나요!', 'python': '클래스에서 중복 속성을 저장하지 않고 `@property`로 즉시 계산하거나 `@lru_cache`로 캐싱하는 원리예요.', 'basic': 'const filtered = useMemo(\n  () => books.filter((b) => b.title.includes(query)),\n  [books, query]\n);', 'bad': '// books와 filteredBooks를 둘 다 useState로 따로 관리!\nconst [books, setBooks] = useState([]);\nconst [filteredBooks, setFilteredBooks] = useState([]);\n// books에서 1권 삭제했는데 filteredBooks 갱신을 깜빡하면 화면 불일치!', 'bad_why': '원본 데이터와 필터 결과를 별도 `useState`에 중복 저장하면 한쪽만 바뀌고 다른 쪽이 옛날 상태로 남는 동기화 버그가 반드시 생겨요.', 'good': "// 원본 state(books, query)만 두고, 필터 목록은 계산(파생값)으로!\nconst [books, setBooks] = useState([]);\nconst [query, setQuery] = useState('');\nconst filteredBooks = useMemo(\n  () => books.filter((b) => b.title.includes(query)),\n  [books, query]\n);", 'good_why': '단일 진실 공급원(Single Source of Truth)을 지키면 `books`가 바뀔 때 검색 결과와 개수가 100% 자동으로 맞춰져요.', 'soc': '관제 경보 큐에서 `SEV1 건수`, `미확인 경보 수`를 별도 state로 쪼개지 않고 `alerts` 배열에서 파생 계산하면 수치 불일치 오판을 막아요.', 'anim_id': 'anim-usestate'}, {'id': 'dict-23', 'num': '23', 'part': 'api', 'part_label': 'Part 5 · FastAPI 연동', 'title': 'fetch() 조회와 response.ok · 3상태 패턴', 'subtitle': 'fetch는 404/500에서도 catch로 안 간다는 핵심 함정', 'analogy': "택배 기사가 '주소 불명(404) 반송장'을 들고 돌아왔을 때, 택배 자체는 도착했으니 정상인 줄 착각하지 않도록 `res.ok` 도장을 꼭 확인하는 거예요.", 'python': '파이썬 `requests`의 `response.raise_for_status()`를 JS `fetch`에서는 `if (!res.ok) throw ...`로 직접 적어야 해요.', 'basic': "const res = await fetch('/books?limit=20');\nif (!res.ok) throw new Error(`요청 실패: ${res.status}`);\nconst data = await res.json();", 'bad': "// res.ok 확인 없이 바로 json() -> 401/500 오류 응답을 도서 데이터로 착각!\ntry {\n  const res = await fetch('/books');\n  const data = await res.json();\n  setBooks(data.items); // 401 응답엔 items가 없어 undefined 크래시!\n} catch (err) {\n  setError('네트워크 오류'); // 401/500은 여기로 오지 않음!\n}", 'bad_why': '`fetch()`는 인터넷이 끊겼을 때만 `catch`로 가고, 서버가 `401`, `403`, `422`, `500`을 줘도 정상 완료로 취급해요.', 'good': "try {\n  const res = await fetch('/books?limit=20');\n  if (res.status === 401) throw new Error('로그인이 필요합니다.');\n  if (!res.ok) throw new Error(`서버 오류 (${res.status})`);\n  const data = await res.json();\n  setBooks(data.items ?? []);\n} catch (err) {\n  setError(err.message);\n}", 'good_why': '상태 코드(`401`, `403`, `res.ok`)를 먼저 검사해 분기하면 실패 이유를 사용자에게 정확히 안내할 수 있어요.', 'soc': '401은 로그인 안내, 403은 권한 부족 안내, 5xx는 장애 안내로 분기하며 관제 대시보드에서는 5xx를 시스템 장애 지표로 집계해요.', 'anim_id': 'anim-useeffect'}, {'id': 'dict-24', 'num': '24', 'part': 'api', 'part_label': 'Part 5 · FastAPI 연동', 'title': 'POST / PATCH 와 Content-Type 3가지', 'subtitle': 'JSON · 로그인 폼(urlencoded) · 파일(multipart) 구분', 'analogy': '일반 도서 등록은 JSON 규격 상자, 로그인(`/auth/token`)은 줄글 신청서, 표지 이미지는 칸막이 도시락통으로 보내야 FastAPI가 `422`를 안 내요.', 'python': 'FastAPI에서 `Pydantic 모델`(JSON), `OAuth2PasswordRequestForm`(urlencoded), `UploadFile`(multipart)에 정확히 대응해요.', 'basic': "// 1) JSON 등록: headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)\n// 2) 로그인: body: new URLSearchParams({ username, password })\n// 3) 이미지 업로드: body: formData (Content-Type 직접 적지 않기!)", 'bad': "// 로그인(/auth/token)에 JSON을 보내면 FastAPI가 422 오류 반환!\nawait fetch('/auth/token', {\n  method: 'POST',\n  headers: { 'Content-Type': 'application/json' },\n  body: JSON.stringify({ username, password })\n});", 'bad_why': 'FastAPI OAuth2 로그인 창구는 `application/x-www-form-urlencoded`만 받도록 약속되어 있어 JSON을 보내면 `422 Unprocessable Entity`가 떠요.', 'good': "// 로그인은 URLSearchParams로 x-www-form-urlencoded 전송!\nconst form = new URLSearchParams({ username, password });\nconst res = await fetch('/auth/token', {\n  method: 'POST',\n  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },\n  body: form\n});", 'good_why': '`URLSearchParams`를 쓰면 이메일의 `@`도 `%40`으로 안전하게 인코딩되어 FastAPI 로그인 API가 `200 OK`로 토큰을 발급해요.', 'soc': '비밀번호는 절대 쿼리 문자열(`?password=...`)에 넣지 말고 반드시 HTTPS 위의 `POST` 요청 본문으로만 보내야 서버 접근 로그 평문 노출을 막아요.', 'anim_id': 'anim-soc-auth'}, {'id': 'dict-25', 'num': '25', 'part': 'api', 'part_label': 'Part 5 · FastAPI 연동', 'title': 'DELETE 와 204 No Content 빈 응답 처리', 'subtitle': '성공인데 본문이 비어 있어 response.json() 하면 터지는 함정', 'analogy': "도서 삭제나 로그아웃은 '잘 지웠습니다!'라는 도장(`204`)만 찍힌 빈 영수증이에요. 빈 영수증에서 JSON 글자를 읽으려 하면 오류가 나요.", 'python': 'FastAPI에서 `status_code=204` 라우터가 `return None`을 돌려주는 상황과 1:1로 맞물려요.', 'basic': "const res = await fetch(`/books/${bookId}`, { method: 'DELETE' });\nif (!res.ok) throw new Error(`삭제 실패 (${res.status})`);\nif (res.status === 204) return null; // 파싱 건너뛰기!\nreturn await res.json();", 'bad': "// 도서 삭제(204) 응답에 습관적으로 res.json() 호출 -> SyntaxError!\nconst res = await fetch(`/books/${bookId}`, { method: 'DELETE' });\nconst data = await res.json(); // Unexpected end of JSON input!\nsetBooks((prev) => prev.filter((b) => b.id !== bookId)); // 도달 못 함!", 'bad_why': 'DB에서는 책이 이미 삭제됐는데 `res.json()`에서 구문 오류가 터져 화면 목록에서는 책이 안 사라지는 혼란이 생겨요.', 'good': "const res = await fetch(`/books/${bookId}`, { method: 'DELETE' });\nif (!res.ok) throw new Error(`삭제 실패 (${res.status})`);\nif (res.status === 204) {\n  setBooks((prev) => prev.filter((b) => b.id !== bookId));\n  return;\n}", 'good_why': '`res.status === 204`일 때 JSON 파싱을 깔끔히 건너뛰고 즉시 UI 상태를 동기화해 오류 없는 삭제 경험을 만들어요.', 'soc': '로그아웃 API도 `204`를 반환해요. 파싱 오류 때문에 로그아웃 후속 정리(세션 상태 초기화)가 중단되지 않게 `204` 분기가 필수예요.', 'anim_id': 'anim-204'}, {'id': 'dict-26', 'num': '26', 'part': 'api', 'part_label': 'Part 5 · FastAPI 연동', 'title': 'JSON.stringify 함정: undefined · null · 시간대(Z)', 'subtitle': 'PATCH 부분 수정 시 왜 필드가 빠지고, 시각이 9시간 어긋날까?', 'analogy': "`undefined`는 신청서에 아예 안 적은 칸(수정 안 함), `null`은 '비워 주세요'라고 적어 낸 칸(삭제)이에요. 시간대에 `Z`가 없으면 UTC를 한국 시각으로 착각해요.", 'python': '파이썬 `None`은 JSON `null`이 되지만, JS의 `undefined`는 JSON 표준에 없어 `JSON.stringify`에서 증발해요.', 'basic': 'JSON.stringify({ title: \'입문\', isbn: undefined }); // \'{"title":"입문"}\'\nJSON.stringify({ title: \'입문\', isbn: null });      // \'{"title":"입문","isbn":null}\'', 'bad': "// 1) isbn을 지우려고 undefined 전송 -> 서버에 필드 자체가 안 감!\nawait fetch('/books/7', {\n  method: 'PATCH',\n  body: JSON.stringify({ isbn: undefined }) // '{}' 전송됨!\n});\n// 2) '2026-11-23T06:58:12' (Z 없음) -> 한국 브라우저에서 9시간 시차 발생!", 'bad_why': "`undefined` 속성은 직렬화 과정에서 삭제되므로 FastAPI가 '수정 요청이 없네'라고 무시하고, 오프셋 없는 UTC 시각은 9시간 틀어져요.", 'good': '// 1) 값을 비울 때는 명시적으로 null 전송!\nawait fetch(\'/books/7\', {\n  method: \'PATCH\',\n  headers: { \'Content-Type\': \'application/json\' },\n  body: JSON.stringify({ isbn: null }) // \'{"isbn":null}\' 전송\n});\n// 2) UTC 문자열엔 \'Z\'를 확인하고 한국 시각으로 포맷팅\nconst kst = new Date(\'2026-11-23T06:58:12Z\').toLocaleString(\'ko-KR\');', 'good_why': '`undefined`(미전송)와 `null`(비우기)을 정확히 구분하고, 시간대 오프셋(`Z` / `+09:00`)을 맞춰 데이터 불일치를 없애요.', 'soc': 'SOC 타임라인 분석에서 UTC/KST 9시간 시차 오류는 공격 순서를 완전히 뒤바꿔 놓아요. ISBN처럼 긴 숫자 ID도 정밀도 손실 방지를 위해 문자열로 다뤄요.', 'anim_id': 'anim-json-patch'}, {'id': 'dict-27', 'num': '27', 'part': 'soc', 'part_label': 'Part 6 · 보안 관제(SOC)', 'title': 'XSS 방어: 자동 이스케이프 vs dangerouslySetInnerHTML', 'subtitle': '관제 대시보드에 외부 로그를 띄울 때 절대 지켜야 할 1원칙', 'analogy': '외부에서 온 수상한 편지(공격자 로그)를 유리창 너머로 글자만 읽는 게 `{log.msg}`(안전)이고, 편지에 적힌 지시를 그대로 실행해 버리는 게 `dangerouslySetInnerHTML`(XSS 위험)예요.', 'python': 'Jinja2에서 자동 이스케이프를 끄는 `| safe`나 브라우저 `innerHTML`과 똑같은 위험이에요.', 'basic': '// 안전: React가 태그 기호(<, >)를 단순 문자로 변환해 출력\n<p>{alert.raw_url}</p>', 'bad': '// 위험(HIGH): 공격자가 보낸 User-Agent나 URL이 HTML로 실행됨!\n<div dangerouslySetInnerHTML={{ __html: alert.user_agent }} />\n// 추가 예외 위험: <a href={untrustedUrl}> (javascript: 프로토콜 주의!)', 'bad_why': '공격자가 요청 헤더나 파라미터에 심은 HTML·스크립트가 관제사의 브라우저에서 그대로 실행되면 운영자 세션이 탈취(Stored XSS)돼요.', 'good': '// 안전: 기본 텍스트 바인딩 + URL은 http/https 프로토콜만 허용\nconst safeHref = /^https?:\\/\\//i.test(link) ? link : \'#\';\n<p>{alert.user_agent}</p>\n<a href={safeHref} rel="noopener noreferrer">링크</a>', 'good_why': 'React의 기본 `{...}` 출력으로 HTML 실행을 차단하고, 예외 지점(`dangerouslySetInnerHTML`, `javascript:` URL)까지 원천 봉쇄해요.', 'soc': '로그의 `User-Agent`, `Referer`, `URI`는 모두 공격자가 마음대로 채울 수 있는 외부 입력이에요. 관제 화면에서는 100% 순수 텍스트로만 출력하세요.', 'anim_id': 'anim-soc-xss'}, {'id': 'dict-28', 'num': '28', 'part': 'soc', 'part_label': 'Part 6 · 보안 관제(SOC)', 'title': '인증 토큰 보관 · SPA 번들 비밀키 · CORS 원칙', 'subtitle': '브라우저 저장소(localStorage) 위험과 실무 인증 설계', 'analogy': '`localStorage`는 책상 위 열려 있는 메모지라 XSS 한 번에 토큰이 털려요. `HttpOnly` 쿠키는 브라우저 금고 안에 넣어 JS가 아예 못 꺼내게 잠그는 거예요.', 'python': "FastAPI 응답에서 `response.set_cookie(..., httponly=True, secure=True, samesite='lax')`로 발급하고 CORS 허용 출처를 명시적으로 고정해요.", 'basic': "// 프론트엔드에는 공개 설정만(VITE_API_BASE_URL), 비밀키는 절대 금지!\nconst res = await fetch(`${API_BASE}/books`, {\n  credentials: 'include' // HttpOnly 쿠키 자동 전송 방식\n});", 'bad': "// 위험 1: 프론트 코드에 비밀키 하드코딩 (JS 번들로 전 세계 공개!)\nconst ADMIN_SECRET = 'sk-live-example-do-not-hardcode';\n// 위험 2: localStorage에 JWT 보관 (XSS 시 즉시 탈취 - HIGH)\nlocalStorage.setItem('access_token', data.access_token);", 'bad_why': 'SPA의 JS 파일은 사용자 브라우저로 통째로 다운로드되므로 비밀키가 즉시 노출되고, `localStorage` 토큰은 JS 한 줄로 탈취돼요.', 'good': "// 1) 비밀키는 반드시 FastAPI 백엔드 환경변수에만 보관\n// 2) 인증 토큰은 HttpOnly + Secure + SameSite 쿠키 전략 우선 검토\n// 3) CORS는 '*' + credentials 조합 불가 -> 허용 출처 명시 고정\nconst res = await fetch(`${API_BASE}/auth/me`, {\n  credentials: 'include'\n});", 'good_why': 'JS가 인증 쿠키에 접근조차 못 하게 격리하고, 백엔드에서 명시적 Origin 화이트리스트와 권한 검증을 수행해 다층 방어를 완성해요.', 'soc': 'CORS는 서버 방화벽이 아니라 브라우저 규칙(`curl`은 우회)이에요. 또 `Network` 탭에서 `Copy as cURL`/HAR을 공유하기 전엔 반드시 쿠키와 토큰을 지우세요!', 'anim_id': 'anim-soc-auth'}]

ANIMATION_SCENARIOS: List[Dict[str, Any]] = [{'id': 'anim-usestate', 'title': '① useState 불변 업데이트', 'tag': 'React 핵심', 'summary': '배열에 push()로 직접 넣으면 왜 화면이 안 바뀌고, [...books, newBook]은 왜 즉시 바뀔까요?', 'repair': {'prompt': "🚨 '도서 추가' 버튼을 눌렀는데 메모리엔 책이 늘었지만 브라우저 화면은 그대로예요! 올바른 수리 칩을 고르세요.", 'chips': [{'label': 'books.push(newBook); setBooks(books);', 'ok': False, 'msg': "push()는 기존 배열의 메모리 주소를 그대로 쓰기 때문에 React가 '변화가 없다'고 판단해 화면을 안 그려요."}, {'label': 'setBooks((prev) => [...prev, newBook]);', 'ok': True, 'msg': '✅ 수리 완료! 스프레드(...)로 새 배열 주소를 만들어 넘기면 React가 즉시 변화를 감지하고 DOM을 갱신해요.'}, {'label': 'books = books.concat(newBook);', 'ok': False, 'msg': 'const 변수에 직접 대입하면 에러가 나고, 무엇보다 setBooks()를 부르지 않으면 React가 재렌더링하지 않아요.'}]}, 'bad': {'badge': '❌ 나쁜 예 · 원본 배열 직접 수정(push)', 'status_type': 'error', 'code': ['function BookShelf() {', "  const [books, setBooks] = useState(['파이썬 입문']);", '  const handleAdd = () => {', "    books.push('리액트 첫걸음'); // 원본 배열 직접 수정!", '    setBooks(books); // 같은 메모리 주소 전달!', '  };', '  return <button onClick={handleAdd}>추가 ({books.length}권)</button>;', '}'], 'steps': [{'line': 2, 'zone': 1, 'status': '정상 초기화', 'packet': "useState(['파이썬 입문'])", 'syntax': 'useState로 상태 상자 books와 변경 함수 setBooks를 만들어요.', 'python': "books = ['파이썬 입문']  # 메모리 주소 #A01", 'internal': "React 메모리에 배열 주소 #A01(['파이썬 입문'])이 등록되고 최초 화면에 '추가 (1권)'이 그려져요.", 'state_box': {'books 주소': '#A01 (길이 1)', '내용': "['파이썬 입문']", '재렌더링': '초기 1회 완료'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권)', 'banner': ''}, 'f12': {'focus': 'elements', 'elements': '<button>추가 (1권)</button>\n<ul>\n  <li>파이썬 입문</li>\n</ul>', 'network': '요청 없음 (로컬 상태 실습)', 'console': '[초기 렌더] books.length = 1', 'application': '저장소 변화 없음'}}, {'line': 3, 'zone': 0, 'status': '클릭 이벤트 발생', 'packet': 'onClick -> handleAdd()', 'syntax': '사용자가 버튼을 클릭해 onClick에 연결된 handleAdd 화살표 함수가 실행돼요.', 'python': 'handle_add() 콜백 실행', 'internal': '브라우저 클릭 이벤트가 React 이벤트 시스템을 거쳐 handleAdd 블록 안으로 진입해요.', 'state_box': {'books 주소': '#A01 (길이 1)', '이벤트': '버튼 클릭됨', '재렌더링': '대기 중'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권) [클릭!]', 'banner': ''}, 'f12': {'focus': 'console', 'elements': '<button>추가 (1권)</button>', 'network': '요청 없음', 'console': '▶ 사용자 클릭: handleAdd() 호출', 'application': '저장소 변화 없음'}}, {'line': 4, 'zone': 1, 'status': '원본 배열 변조 주의', 'packet': 'books.push() [주소 #A01 유지]', 'syntax': '.push()는 새 배열을 만들지 않고 기존 배열(#A01) 내부를 직접 고쳐요.', 'python': "books.append('리액트 첫걸음')  # 주소 #A01 그대로", 'internal': '메모리 속 배열 내용은 2권으로 늘었지만, React에 알리는 setBooks를 통하지 않고 주소 #A01을 몰래 바꿨어요.', 'state_box': {'books 주소': '#A01 (그대로!)', '내용': "['파이썬 입문', '리액트 첫걸음']", '문제': '주소 변화 없음'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권)', 'banner': '⚠️ 메모리엔 2권인데 화면은 아직 1권!'}, 'f12': {'focus': 'console', 'elements': '<button>추가 (1권)</button>  <!-- 변화 없음 -->', 'network': '요청 없음', 'console': '⚠️ 메모리상 books.length === 2 (하지만 화면 미반영)', 'application': '저장소 변화 없음'}}, {'line': 5, 'zone': 1, 'status': '비교 실패 · 무시됨', 'packet': 'Object.is(#A01, #A01) === true', 'syntax': 'setBooks(books)를 호출했지만 이전 주소(#A01)와 새 주소(#A01)가 똑같아요!', 'python': 'old_books is new_books -> True (변경 없음으로 판단)', 'internal': "React는 속도 최적화를 위해 주소(참조)만 비교해요. 주소가 같으니 '바뀐 게 없네'라며 재렌더링을 생략해 버려요!", 'state_box': {'이전 주소': '#A01', '전달 주소': '#A01 (동일!)', 'React 판정': '❌ 재렌더링 생략'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권)', 'banner': '❌ 버그: 화면이 1권에서 멈춰 있음!', 'err': True}, 'f12': {'focus': 'elements', 'elements': '<button>추가 (1권)</button>  <!-- DOM 업데이트 0건! -->\n<ul>\n  <li>파이썬 입문</li>\n</ul>', 'network': '요청 없음', 'console': '❌ 화면 불일치 버그: setBooks(#A01) 무시됨', 'application': '저장소 변화 없음'}}]}, 'good': {'badge': '✅ 좋은 예 · 스프레드(...) 새 배열 불변 업데이트', 'status_type': 'ok', 'code': ['function BookShelf() {', "  const [books, setBooks] = useState(['파이썬 입문']);", '  const handleAdd = () => {', "    setBooks((prev) => [...prev, '리액트 첫걸음']);", '  };', '  return <button onClick={handleAdd}>추가 ({books.length}권)</button>;', '}'], 'steps': [{'line': 2, 'zone': 1, 'status': '정상 초기화', 'packet': "useState(['파이썬 입문'])", 'syntax': '초기 상태 배열을 주소 #A01로 등록해요.', 'python': "books = ['파이썬 입문']  # #A01", 'internal': "초기 화면에 '추가 (1권)'과 도서 1권이 표시돼요.", 'state_box': {'books 주소': '#A01', '내용': "['파이썬 입문']", '재렌더링': '초기 1회'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권)', 'banner': ''}, 'f12': {'focus': 'elements', 'elements': '<button>추가 (1권)</button>\n<ul>\n  <li>파이썬 입문</li>\n</ul>', 'network': '요청 없음', 'console': "[초기 렌더] books = ['파이썬 입문']", 'application': '저장소 변화 없음'}}, {'line': 3, 'zone': 0, 'status': '클릭 이벤트 발생', 'packet': 'onClick -> handleAdd()', 'syntax': '사용자가 버튼을 클릭해 handleAdd 함수가 실행돼요.', 'python': 'handle_add() 실행', 'internal': '클릭 이벤트를 받아 상태 업데이트를 시작해요.', 'state_box': {'books 주소': '#A01', '이벤트': '버튼 클릭됨', '재렌더링': '준비'}, 'ui': {'title': '내 도서함', 'count': 1, 'items': ['파이썬 입문'], 'btn': '추가 (1권) [클릭!]', 'banner': ''}, 'f12': {'focus': 'console', 'elements': '<button>추가 (1권)</button>', 'network': '요청 없음', 'console': '▶ handleAdd() 실행', 'application': '저장소 변화 없음'}}, {'line': 4, 'zone': 1, 'status': '새 배열(#B02) 생성', 'packet': "[...prev, '리액트 첫걸음'] -> #B02", 'syntax': '스프레드(`...prev`)로 기존 항목을 펼치고 새 책을 붙여 완전히 새로운 배열(#B02)을 만들어요.', 'python': "next_books = [*prev, '리액트 첫걸음']  # 새 주소 #B02", 'internal': 'React가 이전 주소(#A01) ≠ 새 주소(#B02)를 즉시 확인하고 재렌더링을 예약해요!', 'state_box': {'이전 주소': '#A01', '새 주소': '#B02 (변경 감지!)', 'React 판정': '✅ 재렌더링 예약'}, 'ui': {'title': '내 도서함', 'count': 2, 'items': ['파이썬 입문', '리액트 첫걸음'], 'btn': '추가 (2권)', 'banner': '✨ 상태 변화 감지 -> 화면 갱신 중'}, 'f12': {'focus': 'console', 'elements': 'Virtual DOM diff 계산 중...', 'network': '요청 없음', 'console': '✅ Object.is(#A01, #B02) === false -> 재렌더링!', 'application': '저장소 변화 없음'}}, {'line': 6, 'zone': 3, 'status': 'DOM 자동 동기화 완료', 'packet': 'DOM 패치: 버튼(2권) + li 추가', 'syntax': 'JSX가 새 books.length(2)로 다시 계산되어 바뀐 DOM 조각만 자동 갱신돼요.', 'python': '선언적 UI 자동 동기화 완료', 'internal': '개발자가 표 행 삽입이나 숫자 갱신을 수동 코딩하지 않아도 버튼 숫자와 목록이 동시에 2권으로 바뀌어요.', 'state_box': {'books 주소': '#B02', '내용': "['파이썬 입문', '리액트 첫걸음']", 'DOM 상태': '✅ 완벽 동기화'}, 'ui': {'title': '내 도서함', 'count': 2, 'items': ['파이썬 입문', '리액트 첫걸음'], 'btn': '추가 (2권)', 'banner': '✅ DOM 자동 동기화 완료!', 'ok': True}, 'f12': {'focus': 'elements', 'elements': '<button>추가 (2권)</button>  <!-- 자동 변경! -->\n<ul>\n  <li>파이썬 입문</li>\n  <li>리액트 첫걸음</li>  <!-- 자동 삽입! -->\n</ul>', 'network': '요청 없음', 'console': '✅ 렌더 완료 (books.length = 2)', 'application': '저장소 변화 없음'}}]}}, {'id': 'anim-useeffect', 'title': '② useEffect 무한 루프 vs [] 1회 조회', 'tag': 'Hooks · API', 'summary': 'useEffect 끝의 빈 배열 []을 빼먹으면 왜 FastAPI 서버에 요청이 끝없이 폭주할까요?', 'repair': {'prompt': '🚨 페이지를 열기만 했는데 FastAPI 서버에 GET /books 요청이 초당 수십 번씩 폭주하고 있어요! 원인을 수리하세요.', 'chips': [{'label': 'useEffect 끝의 두 번째 인자에 빈 배열 [] 추가', 'ok': True, 'msg': '✅ 수리 완료! `useEffect(..., [])`로 빈 의존성 배열을 넣으면 컴포넌트가 처음 열릴 때 딱 1번만 조회해요.'}, {'label': 'setBooks(data.items) 줄을 삭제한다', 'ok': False, 'msg': 'setBooks를 지우면 무한 루프는 멈추지만 받아 온 도서 목록이 화면에 전혀 표시되지 않아요.'}, {'label': '의존성 배열에 [books]를 넣는다', 'ok': False, 'msg': 'books가 바뀔 때마다 useEffect가 다시 돌고 안에서 setBooks로 또 books를 바꾸므로 무한 루프가 더 확실해져요!'}]}, 'bad': {'badge': '❌ 나쁜 예 · 의존성 배열 [] 누락 (무한 API 폭주!)', 'status_type': 'loop', 'code': ['function BookListPage() {', '  const [books, setBooks] = useState([]);', '  useEffect(() => {', "    fetch('http://127.0.0.1:8000/books?limit=3')", '      .then((res) => res.json())', '      .then((data) => setBooks(data.items));', '  }); // <-- 의존성 배열 [] 빠짐!!', '  return <div>도서 {books.length}권</div>;', '}'], 'steps': [{'line': 2, 'zone': 0, 'status': '컴포넌트 마운트', 'packet': '최초 렌더링 (books=[])', 'syntax': '화면이 처음 열리며 빈 배열([])로 첫 화면을 그려요.', 'python': 'books = []', 'internal': "최초 DOM에 '도서 0권'이 그려진 직후 useEffect가 대기열에서 깨어나요.", 'state_box': {'렌더 횟수': '1회', 'API 호출': '0회', '의존성 배열': '없음 (매번 실행!)'}, 'ui': {'title': '도서 목록', 'count': 0, 'items': [], 'banner': '화면 초기 로딩...'}, 'f12': {'focus': 'network', 'elements': '<div>도서 0권</div>', 'network': '(대기 중)', 'console': '[Render #1] 초기 화면 그림', 'application': '저장소 변화 없음'}}, {'line': 4, 'zone': 2, 'status': 'FastAPI 1차 요청', 'packet': 'GET /books?limit=3 -> 200 OK', 'syntax': 'useEffect 내부의 fetch가 FastAPI 백엔드에 도서 목록을 요청해요.', 'python': "res = await httpx.get('/books?limit=3')", 'internal': 'FastAPI가 200 OK와 함께 JSON 도서 목록(3권)을 돌려줘요.', 'state_box': {'렌더 횟수': '1회', 'API 호출': '1회', '응답': '200 OK (3권)'}, 'ui': {'title': '도서 목록', 'count': 0, 'items': [], 'banner': 'FastAPI 응답 수신 중...'}, 'f12': {'focus': 'network', 'elements': '<div>도서 0권</div>', 'network': 'GET /books?limit=3   200 OK   application/json (1회)', 'console': '▶ GET /books 응답 도착', 'application': '저장소 변화 없음'}}, {'line': 6, 'zone': 1, 'status': 'setBooks -> 재렌더링!', 'packet': 'setBooks(새 배열 3권)', 'syntax': '응답 JSON의 items를 setBooks에 넣어 화면을 다시 그리게 만들어요.', 'python': "books = data['items'] -> 컴포넌트 재실행", 'internal': 'books가 새 배열로 바뀌었으므로 React가 BookListPage를 2번째로 다시 렌더링해요.', 'state_box': {'렌더 횟수': '2회', 'API 호출': '1회', '다음 단계': 'useEffect 또 실행!'}, 'ui': {'title': '도서 목록', 'count': 3, 'items': ['파이썬 입문', 'FastAPI 실전', '보안 관제'], 'banner': '⚠️ 2번째 렌더링 완료...'}, 'f12': {'focus': 'elements', 'elements': '<div>도서 3권</div>', 'network': 'GET /books?limit=3   200 OK (1회)', 'console': '[Render #2] 3권 표시됨', 'application': '저장소 변화 없음'}}, {'line': 7, 'zone': 2, 'status': '🚨 무한 루프 폭주!', 'packet': 'GET /books x 47회 반복 폭주!', 'syntax': '7번 줄에 `[]`가 없어서 재렌더링될 때마다 useEffect가 또 실행되고, 또 setBooks를 불러요!', 'python': "while True: fetch('/books')  # 무한 반복!", 'internal': '렌더 → fetch → setBooks → 렌더 → fetch 무한 순환! 브라우저가 느려지고 FastAPI 로그와 SOC에 트래픽 폭주 경보가 울려요.', 'state_box': {'렌더 횟수': '47회 (계속 증가!)', 'API 호출': '47회 폭주!', 'SOC 위험': '자체 DoS 트래픽'}, 'ui': {'title': '도서 목록', 'count': 3, 'items': ['파이썬 입문', 'FastAPI 실전', '보안 관제'], 'banner': '🚨 무한 루프! GET /books 47회 연속 호출 중...', 'err': True}, 'f12': {'focus': 'network', 'elements': '<div>도서 3권</div>  (계속 깜빡임)', 'network': 'GET /books?limit=3  200 OK\nGET /books?limit=3  200 OK\nGET /books?limit=3  200 OK\n... (47건 연속 폭주!)', 'console': '🚨 [경고] 무한 재렌더링 및 API 폭주 감지!', 'application': '저장소 변화 없음'}}]}, 'good': {'badge': '✅ 좋은 예 · 빈 배열 [] 로 최초 1회만 깔끔 조회', 'status_type': 'ok', 'code': ['function BookListPage() {', '  const [books, setBooks] = useState([]);', '  useEffect(() => {', '    async function load() {', "      const res = await fetch('http://127.0.0.1:8000/books?limit=3');", '      if (!res.ok) return;', '      const data = await res.json();', '      setBooks(data.items ?? []);', '    }', '    load();', '  }, []); // <-- 빈 배열: 마운트 시 딱 1회만!', '  return <div>도서 {books.length}권</div>;', '}'], 'steps': [{'line': 2, 'zone': 0, 'status': '컴포넌트 마운트', 'packet': '최초 렌더링 (books=[])', 'syntax': '초기 상태 빈 배열로 컴포넌트를 화면에 올려요.', 'python': 'books = []', 'internal': '초기 화면을 그린 뒤, `[]`가 붙은 useEffect를 딱 1회 예약해요.', 'state_box': {'렌더 횟수': '1회', 'API 호출': '0회', '의존성 배열': '[] (1회 제한)'}, 'ui': {'title': '도서 목록', 'count': 0, 'items': [], 'banner': '도서 불러오는 중...'}, 'f12': {'focus': 'network', 'elements': '<div>도서 0권</div>', 'network': '(요청 준비 중)', 'console': '[Render #1] 마운트 완료', 'application': '저장소 변화 없음'}}, {'line': 5, 'zone': 2, 'status': 'FastAPI 1회 요청', 'packet': 'GET /books?limit=3 -> 200 OK', 'syntax': 'await fetch로 FastAPI에서 도서 목록을 요청하고 `res.ok`를 먼저 확인해요.', 'python': "res = await client.get('/books?limit=3'); res.raise_for_status()", 'internal': '서버에서 200 OK JSON 응답이 도착해 다음 줄의 `res.json()`으로 넘어가요.', 'state_box': {'렌더 횟수': '1회', 'API 호출': '1회', '상태 코드': '200 OK'}, 'ui': {'title': '도서 목록', 'count': 0, 'items': [], 'banner': 'JSON 데이터 수신 완료'}, 'f12': {'focus': 'network', 'elements': '<div>도서 0권</div>', 'network': 'GET /books?limit=3   200 OK   {"total":12,"items":[...3건]}', 'console': '▶ GET /books -> 200 OK', 'application': '저장소 변화 없음'}}, {'line': 8, 'zone': 1, 'status': '상태 업데이트', 'packet': 'setBooks(data.items ?? [])', 'syntax': '`?? []`로 안전하게 배열을 꺼내 setBooks에 전달해요.', 'python': "books = data.get('items') or []", 'internal': 'books 상태가 3권으로 바뀌고 2번째 렌더링이 실행돼요.', 'state_box': {'렌더 횟수': '2회', 'API 호출': '1회', 'books 길이': '3권'}, 'ui': {'title': '도서 목록', 'count': 3, 'items': ['파이썬 입문', 'FastAPI 실전', '보안 관제'], 'banner': '화면 렌더링 중...'}, 'f12': {'focus': 'elements', 'elements': '<div>도서 3권</div>', 'network': 'GET /books?limit=3   200 OK (총 1건)', 'console': '[Render #2] 3권 반영', 'application': '저장소 변화 없음'}}, {'line': 11, 'zone': 3, 'status': '✅ 깔끔 종료 (재호출 0)', 'packet': '[] 확인 -> useEffect 건너뜀', 'syntax': '11번 줄의 빈 배열 `[]` 덕분에 2번째 렌더링 뒤에는 useEffect를 다시 실행하지 않아요!', 'python': '초기 1회 조회 완료, 대기 상태 전환', 'internal': '네트워크 요청은 정확히 1회로 끝나고 화면에는 3권이 안정적으로 표시돼요.', 'state_box': {'렌더 횟수': '2회 (종료)', 'API 호출': '총 1회 (최적!)', 'DOM 상태': '✅ 안정'}, 'ui': {'title': '도서 목록', 'count': 3, 'items': ['파이썬 입문', 'FastAPI 실전', '보안 관제'], 'banner': '✅ 총 1회 조회 후 안정적으로 완료!', 'ok': True}, 'f12': {'focus': 'network', 'elements': '<div>도서 3권</div>', 'network': 'GET /books?limit=3   200 OK   (총 1건 — 추가 요청 없음!)', 'console': '✅ 완료: 의존성 배열 []로 재요청 차단됨', 'application': '저장소 변화 없음'}}]}}, {'id': 'anim-204', 'title': '③ DELETE & 204 No Content 함정', 'tag': 'FastAPI 연동', 'summary': '도서 삭제 API가 204 No Content(빈 본문)를 돌려줄 때 response.json()을 부르면 왜 터질까요?', 'repair': {'prompt': '🚨 도서 삭제를 눌렀는데 DB에선 지워졌지만 화면에서 SyntaxError가 터지고 책이 안 사라져요! 고쳐 보세요.', 'chips': [{'label': 'if (res.status === 204) 분기로 json() 건너뛰기', 'ok': True, 'msg': '✅ 수리 완료! 204는 본문이 없는 성공 응답이므로 `res.json()`을 건너뛰고 즉시 목록에서 filter 제거해야 해요.'}, {'label': 'JSON.stringify(res)로 문자열 변환 후 파싱', 'ok': False, 'msg': '응답 본문 자체가 비어 있는 것이 원인이므로 stringify를 해도 해결되지 않아요.'}, {'label': "method를 'DELETE'에서 'GET'으로 변경", 'ok': False, 'msg': 'REST API에서 삭제는 반드시 DELETE 메서드예요. GET으로 바꾸면 삭제 자체가 안 돼요.'}]}, 'bad': {'badge': '❌ 나쁜 예 · 204 빈 응답에 res.json() 호출 (크래시!)', 'status_type': 'error', 'code': ['const handleDelete = async (bookId) => {', "  const res = await fetch(`/books/${bookId}`, { method: 'DELETE' });", '  const data = await res.json(); // 204 빈 본문 파싱 시도!', '  setBooks((prev) => prev.filter((b) => b.id !== bookId));', '};'], 'steps': [{'line': 1, 'zone': 0, 'status': '삭제 버튼 클릭', 'packet': 'handleDelete(7) 호출', 'syntax': "7번 도서('파이썬 입문') 옆의 삭제 버튼을 클릭했어요.", 'python': 'await handle_delete(book_id=7)', 'internal': '비동기 함수 handleDelete가 bookId=7을 받아 실행돼요.', 'state_box': {'대상 ID': '7번 도서', '현재 목록': '2권', '상태': '삭제 시작'}, 'ui': {'title': '도서 목록', 'count': 2, 'items': ['#7 파이썬 입문 [삭제 클릭!]', '#8 FastAPI 실전'], 'banner': '삭제 요청 중...'}, 'f12': {'focus': 'network', 'elements': '<li key=7>파이썬 입문</li>\n<li key=8>FastAPI 실전</li>', 'network': '요청 준비: DELETE /books/7', 'console': '▶ handleDelete(7) 시작', 'application': '저장소 변화 없음'}}, {'line': 2, 'zone': 2, 'status': 'FastAPI 204 성공 반환', 'packet': 'DELETE /books/7 -> 204 (본문 비어 있음)', 'syntax': 'FastAPI가 DB에서 7번 도서를 삭제하고 본문이 비어 있는 `204 No Content`를 보내요.', 'python': "@router.delete('/{book_id}', status_code=204) -> return None", 'internal': '서버 처리는 완벽히 성공했어요! 단, 응답 본문(Body) 길이는 0바이트(빈 문자열 `""`)예요.', 'state_box': {'HTTP 상태': '204 No Content', '응답 본문': '"" (0 bytes)', 'DB 상태': '7번 삭제됨'}, 'ui': {'title': '도서 목록', 'count': 2, 'items': ['#7 파이썬 입문', '#8 FastAPI 실전'], 'banner': '서버에서 204 No Content 도착'}, 'f12': {'focus': 'network', 'elements': '<li key=7>파이썬 입문</li>\n<li key=8>FastAPI 실전</li>', 'network': 'DELETE /books/7   204 No Content   0 B   (응답 본문 없음)', 'console': '▶ 응답 도착: status = 204', 'application': '저장소 변화 없음'}}, {'line': 3, 'zone': 1, 'status': '🚨 SyntaxError 크래시!', 'packet': "JSON.parse('') -> 구문 오류!", 'syntax': '빈 문자열 `""`을 `res.json()`으로 해석하려다 즉시 예외가 터져 함수가 중단돼요!', 'python': "json.loads('') -> JSONDecodeError!", 'internal': '3번 줄에서 프로그램이 튕겨 나가면서, 정작 화면 목록을 지워 줄 4번 줄(`setBooks`)에 도달하지 못해요!', 'state_box': {'오류': 'SyntaxError', '4번 줄 도달': '❌ 실패', '화면/DB 상태': '불일치 발생!'}, 'ui': {'title': '도서 목록', 'count': 2, 'items': ['#7 파이썬 입문 (유령!)', '#8 FastAPI 실전'], 'banner': '❌ SyntaxError: Unexpected end of JSON input!', 'err': True}, 'f12': {'focus': 'console', 'elements': '<li key=7>파이썬 입문</li> <!-- 지워지지 않음! -->', 'network': 'DELETE /books/7   204 No Content   0 B', 'console': '❌ Uncaught (in promise) SyntaxError: Unexpected end of JSON input', 'application': '저장소 변화 없음'}}]}, 'good': {'badge': '✅ 좋은 예 · 204 상태 코드 분기로 안전 삭제', 'status_type': 'ok', 'code': ['const handleDelete = async (bookId) => {', "  const res = await fetch(`/books/${bookId}`, { method: 'DELETE' });", '  if (!res.ok) throw new Error(`삭제 실패 (${res.status})`);', '  if (res.status === 204) {', '    setBooks((prev) => prev.filter((b) => b.id !== bookId));', '  }', '};'], 'steps': [{'line': 2, 'zone': 2, 'status': 'FastAPI 204 수신', 'packet': 'DELETE /books/7 -> 204 No Content', 'syntax': 'DELETE 요청을 보내고 FastAPI로부터 204 응답 봉투를 받아요.', 'python': "res = await client.delete('/books/7')", 'internal': '204는 2xx 대역이므로 `res.ok`는 `true`이고 본문은 비어 있어요.', 'state_box': {'HTTP 상태': '204 (ok=true)', '본문': '비어 있음 (0 B)', '다음': '상태 분기'}, 'ui': {'title': '도서 목록', 'count': 2, 'items': ['#7 파이썬 입문', '#8 FastAPI 실전'], 'banner': '204 응답 확인 중...'}, 'f12': {'focus': 'network', 'elements': '<li key=7>파이썬 입문</li>\n<li key=8>FastAPI 실전</li>', 'network': 'DELETE /books/7   204 No Content   0 B', 'console': '▶ DELETE /books/7 -> 204 OK', 'application': '저장소 변화 없음'}}, {'line': 4, 'zone': 1, 'status': '204 분기 통과', 'packet': 'res.json() 건너뜀!', 'syntax': '`res.status === 204`를 먼저 확인해 JSON 파싱을 시도하지 않고 바로 통과해요.', 'python': 'if res.status_code == 204:  # json() 호출 안 함', 'internal': 'SyntaxError 위험을 완전히 피해 5번 줄 상태 갱신으로 안전하게 진입해요.', 'state_box': {'JSON 파싱': '건너뜀 (안전)', '오류': '0건', '동작': 'filter 실행'}, 'ui': {'title': '도서 목록', 'count': 2, 'items': ['#7 파이썬 입문', '#8 FastAPI 실전'], 'banner': '204 감지 -> 파싱 생략'}, 'f12': {'focus': 'console', 'elements': '업데이트 준비 중...', 'network': 'DELETE /books/7   204 No Content', 'console': '✅ status === 204 확인 -> res.json() 생략', 'application': '저장소 변화 없음'}}, {'line': 5, 'zone': 3, 'status': '✅ 목록 DOM 동기화', 'packet': 'filter(b.id !== 7) -> 1권 남음', 'syntax': '`.filter()`로 7번 도서만 제외한 새 배열을 만들어 화면에서 깔끔하게 제거해요.', 'python': "books = [b for b in prev if b['id'] != 7]", 'internal': "DB와 브라우저 화면이 모두 1권('#8 FastAPI 실전')으로 완벽하게 일치해요.", 'state_box': {'남은 도서': '1권 (#8)', '에러': '없음', '동기화': '✅ 완료'}, 'ui': {'title': '도서 목록', 'count': 1, 'items': ['#8 FastAPI 실전'], 'banner': '✅ 7번 도서 깔끔하게 삭제 완료!', 'ok': True}, 'f12': {'focus': 'elements', 'elements': '<ul>\n  <li key=8>FastAPI 실전</li>  <!-- #7 행만 깔끔 제거! -->\n</ul>', 'network': 'DELETE /books/7   204 No Content   0 B', 'console': '✅ 삭제 및 상태 동기화 완료 (남은 1권)', 'application': '저장소 변화 없음'}}]}}, {'id': 'anim-list-key', 'title': '④ 목록 렌더링(.map) & key 밀림 버그', 'tag': 'JSX · 목록', 'summary': 'key에 배열 순서(index)를 쓰면 맨 앞 항목을 지웠을 때 왜 엉뚱한 책에 메모가 붙을까요?', 'repair': {'prompt': "🚨 1번 책('파이썬 입문')을 지웠는데, 1번 책에 적어 둔 메모가 2번 책('FastAPI 실전') 입력창으로 옮겨붙었어요!", 'chips': [{'label': 'key={index} 를 key={book.id} 로 교체', 'ok': True, 'msg': '✅ 수리 완료! 절대 변하지 않는 고유 ID(book.id)를 key로 주면 각 줄의 입력창 상태가 정확히 자기 주인을 따라가요.'}, {'label': 'key 속성을 아예 지워 버린다', 'ok': False, 'msg': 'key를 아예 빼면 React가 내부적으로 index를 기본 key로 써 버려 똑같은 밀림 버그 + 콘솔 경고가 발생해요.'}, {'label': 'key={Math.random()} 으로 매번 새 번호 생성', 'ok': False, 'msg': '매 렌더링마다 key가 바뀌면 React가 입력창을 매번 파괴했다 새로 만들어 글자를 한 글자 칠 때마다 포커스가 날아가요!'}]}, 'bad': {'badge': '❌ 나쁜 예 · key={index} 사용 (삭제 시 입력값 밀림!)', 'status_type': 'error', 'code': ['<ul>', '  {books.map((book, index) => (', '    <li key={index}>', '      <span>{book.title}</span>', '      <input defaultValue={memo} />', '    </li>', '  ))}', '</ul>'], 'steps': [{'line': 2, 'zone': 1, 'status': '초기 목록 2권 렌더링', 'packet': 'index 0: 파이썬 / index 1: FastAPI', 'syntax': '`.map((book, index) => ...)`로 배열 순서 번호(0, 1)를 key로 붙였어요.', 'python': 'for index, book in enumerate(books):', 'internal': "사용자가 0번 줄('파이썬 입문') 입력창에 '중요!'라고 메모를 적어 둔 상태예요.", 'state_box': {'key=0': '파이썬 입문 [메모: 중요!]', 'key=1': 'FastAPI 실전 [메모: 빈칸]'}, 'ui': {'title': '도서 메모 목록', 'count': 2, 'items': ["[key=0] 파이썬 입문 | 메모: '중요!'", "[key=1] FastAPI 실전 | 메모: ''"], 'banner': '0번 책 삭제 버튼 클릭 예정'}, 'f12': {'focus': 'elements', 'elements': "<li key=0>파이썬 입문 <input value='중요!'></li>\n<li key=1>FastAPI 실전 <input value=''></li>", 'network': '요청 없음', 'console': '[초기 렌더] 2권 (key=0, key=1)', 'application': '저장소 변화 없음'}}, {'line': 3, 'zone': 0, 'status': '맨 앞 도서 삭제!', 'packet': "배열: ['FastAPI 실전'] -> index가 0으로 당겨짐!", 'syntax': "'파이썬 입문'이 사라지면서 'FastAPI 실전'의 배열 순서(index)가 1에서 0으로 바뀌었어요!", 'python': "books = ['FastAPI 실전']  # 이제 index 0!", 'internal': "React는 '어? key=0이 그대로 살아있네? 그럼 기존 0번 <input>(메모: 중요!)을 재사용하고 글자만 FastAPI로 바꾸자!'고 착각해요!", 'state_box': {'새 key=0': 'FastAPI 실전', '재사용된 input': "메모: '중요!' (엉뚱한 책!)", '버그': '데이터 뒤섞임!'}, 'ui': {'title': '도서 메모 목록', 'count': 1, 'items': ["[key=0] FastAPI 실전 | 메모: '중요!' (⚠️ 오작동!)"], 'banner': '❌ 버그! 지운 책의 메모가 남은 책에 붙어 버림!', 'err': True}, 'f12': {'focus': 'elements', 'elements': "<li key=0>FastAPI 실전 <input value='중요!'></li> <!-- DOM 재사용 착각! -->", 'network': '요청 없음', 'console': '⚠️ key에 index 사용으로 인한 상태 밀림 발생!', 'application': '저장소 변화 없음'}}]}, 'good': {'badge': '✅ 좋은 예 · 고유 key={book.id} 사용', 'status_type': 'ok', 'code': ['<ul>', '  {books.map((book) => (', '    <li key={book.id}>', '      <span>{book.title}</span>', '      <input defaultValue={memo} />', '    </li>', '  ))}', '</ul>'], 'steps': [{'line': 3, 'zone': 1, 'status': '고유 ID key 부여', 'packet': 'key=101(파이썬) / key=102(FastAPI)', 'syntax': 'DB 기본키인 `book.id`(101, 102)를 각 `<li>`의 고유 key로 지정해요.', 'python': 'Primary Key(101, 102)로 항목 식별', 'internal': "101번('파이썬 입문') 입력창에 '중요!' 메모가, 102번('FastAPI 실전') 입력창은 빈칸으로 연결돼요.", 'state_box': {'key=101': '파이썬 입문 [메모: 중요!]', 'key=102': 'FastAPI 실전 [메모: 빈칸]'}, 'ui': {'title': '도서 메모 목록', 'count': 2, 'items': ["[id=101] 파이썬 입문 | 메모: '중요!'", "[id=102] FastAPI 실전 | 메모: ''"], 'banner': '101번 도서 삭제 예정'}, 'f12': {'focus': 'elements', 'elements': "<li key=101>파이썬 입문 <input value='중요!'></li>\n<li key=102>FastAPI 실전 <input value=''></li>", 'network': '요청 없음', 'console': '[초기 렌더] 고유 key=101, 102', 'application': '저장소 변화 없음'}}, {'line': 3, 'zone': 3, 'status': '✅ 101번만 정밀 제거', 'packet': 'key=101 제거 · key=102 그대로 유지', 'syntax': "101번이 삭제돼도 'FastAPI 실전'의 key는 여전히 `102`예요!", 'python': '101번 DOM 노드만 정확히 삭제', 'internal': "React가 key=101 요소와 그 메모('중요!')를 함께 깔끔히 지우고, key=102 요소의 빈 입력창을 정확히 보존해요.", 'state_box': {'제거됨': 'key=101 (메모 포함 삭제)', '유지됨': 'key=102 (빈칸 정상 유지)'}, 'ui': {'title': '도서 메모 목록', 'count': 1, 'items': ["[id=102] FastAPI 실전 | 메모: ''"], 'banner': '✅ 101번만 깔끔 제거, 102번 상태 완벽 보존!', 'ok': True}, 'f12': {'focus': 'elements', 'elements': "<ul>\n  <li key=102>FastAPI 실전 <input value=''></li>  <!-- 정확 보존! -->\n</ul>", 'network': '요청 없음', 'console': '✅ key=101 언마운트, key=102 유지 완료', 'application': '저장소 변화 없음'}}]}}, {'id': 'anim-form', 'title': '⑤ 폼 제출 & e.preventDefault()', 'tag': 'SPA · 이벤트', 'summary': '도서 등록 폼에서 e.preventDefault()를 빼먹으면 왜 페이지가 깜빡이며 모든 state가 날아갈까요?', 'repair': {'prompt': "🚨 '도서 등록' 버튼을 누르는 순간 화면이 하얗게 새로고침되면서 로그인 상태와 입력값이 전부 초기화돼요!", 'chips': [{'label': '핸들러 첫 줄에 e.preventDefault(); 추가', 'ok': True, 'msg': '✅ 수리 완료! 브라우저의 구식 MPA 폼 새로고침을 막고 React가 fetch POST로 부드럽게 전송해요.'}, {'label': "button의 type='submit'을 삭제", 'ok': False, 'msg': 'type을 빼도 <form> 안의 기본 버튼 타입은 submit이라 여전히 새로고침돼요.'}, {'label': "setTitle('')를 맨 위로 옮긴다", 'ok': False, 'msg': '입력창만 먼저 비울 뿐 브라우저의 기본 페이지 새로고침 동작 자체를 막지 못해요.'}]}, 'bad': {'badge': '❌ 나쁜 예 · e.preventDefault() 누락 (MPA 전체 새로고침!)', 'status_type': 'error', 'code': ['const handleSubmit = (e) => {', '  // e.preventDefault() 빠짐!!', "  fetch('/books', { method: 'POST', body: JSON.stringify({ title }) });", "  setTitle('');", '};'], 'steps': [{'line': 1, 'zone': 0, 'status': '폼 제출 발생', 'packet': '<form onSubmit={handleSubmit}>', 'syntax': "사용자가 제목 '네트워크 기초'를 적고 [도서 등록]을 눌렀어요.", 'python': 'on_submit(event) 시작', 'internal': 'handleSubmit이 호출됨과 동시에 브라우저의 기본 폼 제출(페이지 이동) 타이머도 같이 작동해요.', 'state_box': {'입력값 title': "'네트워크 기초'", 'preventDefault': '❌ 호출 안 됨'}, 'ui': {'title': '도서 등록 폼', 'count': 1, 'items': ["입력값: '네트워크 기초'"], 'btn': '도서 등록 [제출!]', 'banner': ''}, 'f12': {'focus': 'network', 'elements': "<form><input value='네트워크 기초'></form>", 'network': 'POST /books (전송 시도...)', 'console': '▶ handleSubmit 실행', 'application': '메모리 상태 존재'}}, {'line': 2, 'zone': 3, 'status': '🚨 전체 새로고침(Doc)!', 'packet': 'GET / (HTML 재로드) -> fetch 취소!', 'syntax': 'e.preventDefault()가 없어서 브라우저가 페이지를 통째로 새로고침(MPA 방식)해 버려요!', 'python': 'SPA 프로세스 강제 재시작 -> 메모리 초기화', 'internal': '날아가던 `POST /books` 요청은 `(canceled)`로 끊기고, React의 모든 useState가 초기값으로 리셋돼요!', 'state_box': {'브라우저 동작': '전체 새로고침!', 'POST 요청': '❌ canceled', 'React state': '전부 초기화!'}, 'ui': {'title': '도서 등록 폼', 'count': 0, 'items': [], 'btn': '도서 등록', 'banner': '❌ 페이지 새로고침으로 POST 취소 & 상태 초기화!', 'err': True}, 'f12': {'focus': 'network', 'elements': '<!-- DOM 전체 재생성됨 -->', 'network': 'POST /books   (canceled)\nGET /index.html   200 OK   Doc (전체 새로고침!)', 'console': '❌ Navigated to http://localhost:5173/? (이전 로그 소실)', 'application': '메모리 내 state 증발'}}]}, 'good': {'badge': '✅ 좋은 예 · e.preventDefault()로 SPA 유지 + POST', 'status_type': 'ok', 'code': ['const handleSubmit = async (e) => {', '  e.preventDefault(); // 브라우저 기본 새로고침 차단!', "  const res = await fetch('/books', {", "    method: 'POST',", "    headers: { 'Content-Type': 'application/json' },", '    body: JSON.stringify({ title })', '  });', "  if (res.ok) setTitle('');", '};'], 'steps': [{'line': 2, 'zone': 0, 'status': '새로고침 차단 성공', 'packet': 'e.preventDefault()', 'syntax': '첫 줄에서 `e.preventDefault()`를 불러 브라우저의 기본 새로고침을 멈춰요.', 'python': 'SPA 화면 유지 잠금', 'internal': '페이지 깜빡임 없이 현재 React 상태를 그대로 유지한 채 비동기 통신으로 넘어가요.', 'state_box': {'입력값 title': "'네트워크 기초'", 'preventDefault': '✅ 차단됨', '화면': '깜빡임 없음'}, 'ui': {'title': '도서 등록 폼', 'count': 1, 'items': ["입력값: '네트워크 기초'"], 'btn': '등록 중...', 'banner': '새로고침 차단됨 -> API 전송 준비'}, 'f12': {'focus': 'console', 'elements': "<form><input value='네트워크 기초'></form>", 'network': '(준비 중)', 'console': '✅ e.preventDefault() 실행 — SPA 유지', 'application': '상태 안전 유지'}}, {'line': 3, 'zone': 2, 'status': 'FastAPI POST 201', 'packet': 'POST /books -> 201 Created', 'syntax': 'JSON 헤더와 함께 `JSON.stringify({ title })`을 FastAPI로 전송해요.', 'python': "await client.post('/books', json={'title': title})", 'internal': 'FastAPI가 새 도서를 DB에 저장하고 `201 Created`와 생성된 도서 JSON을 반환해요.', 'state_box': {'HTTP 상태': '201 Created', 'Content-Type': 'application/json', '본문': '{"title":"네트워크 기초"}'}, 'ui': {'title': '도서 등록 폼', 'count': 1, 'items': ["입력값: '네트워크 기초'"], 'btn': '등록 완료', 'banner': 'FastAPI 201 Created 수신!'}, 'f12': {'focus': 'network', 'elements': '<form>...</form>', 'network': 'POST /books   201 Created   application/json\nRequest: {"title":"네트워크 기초"}', 'console': '▶ POST /books -> 201 Created', 'application': '상태 안전 유지'}}, {'line': 8, 'zone': 3, 'status': '✅ 입력창 초기화 완료', 'packet': "setTitle('') -> DOM 부분 갱신", 'syntax': "등록이 성공했으므로 입력창 상태만 깔끔하게 빈 문자열(`''`)로 비워요.", 'python': "title = ''", 'internal': '전체 새로고침 없이 새 도서가 목록에 추가되고 입력창만 깨끗이 비워져요.', 'state_box': {'입력값 title': "'' (비워짐)", '목록': '네트워크 기초 추가됨', 'Doc 요청': '0건 (진짜 SPA!)'}, 'ui': {'title': '도서 등록 폼', 'count': 2, 'items': ['파이썬 입문', '네트워크 기초 (신규!)'], 'btn': '도서 등록', 'banner': '✅ 새로고침 없이 도서 등록 완료!', 'ok': True}, 'f12': {'focus': 'elements', 'elements': "<input value=''>\n<li>네트워크 기초</li>  <!-- 부분 DOM만 갱신! -->", 'network': 'POST /books   201 Created   (Doc 새로고침 0건!)', 'console': '✅ 등록 완료 및 입력창 초기화', 'application': '상태 안전 유지'}}]}}, {'id': 'anim-json-patch', 'title': '⑥ JSON 직렬화: undefined vs null', 'tag': 'S1-P4 · JSON', 'summary': 'PATCH 수정 시 ISBN을 지우려고 undefined를 넣으면 왜 서버에 아무것도 안 갈까요?', 'repair': {'prompt': '🚨 도서의 ISBN을 비우려고 PATCH 요청을 보냈는데, Network 탭을 보니 요청 본문이 빈 `{}`로 날아갔어요!', 'chips': [{'label': 'isbn: undefined 를 isbn: null 로 변경', 'ok': True, 'msg': '✅ 수리 완료! JSON 표준에는 null만 존재하므로 `{"isbn":null}`이 그대로 서버에 도착해 필드를 비워요.'}, {'label': 'JSON.stringify 대신 JSON.parse 사용', 'ok': False, 'msg': 'JSON.parse는 문자열을 객체로 뜯는 함수라 서버 전송용 직렬화에 쓸 수 없어요.'}, {'label': "isbn: 'undefined' 문자열로 넣기", 'ok': False, 'msg': "DB의 ISBN 칸이 비워지는 게 아니라 글자 그대로 'undefined'가 저장돼 버려요!"}]}, 'bad': {'badge': '❌ 나쁜 예 · PATCH에 undefined 전달 (직렬화 시 증발!)', 'status_type': 'error', 'code': ['const payload = { isbn: undefined };', 'const body = JSON.stringify(payload);', "await fetch('/books/7', {", "  method: 'PATCH',", "  headers: { 'Content-Type': 'application/json' },", '  body', '});'], 'steps': [{'line': 1, 'zone': 1, 'status': '수정 객체 생성', 'packet': '{ isbn: undefined }', 'syntax': 'ISBN을 지우고 싶어서 JS 객체에 `undefined`를 넣었어요.', 'python': '# 파이썬에는 undefined가 없음 (JS 고유 개념)', 'internal': 'JS 메모리 안에는 `isbn` 키가 보이지만 값은 미정의(`undefined`) 상태예요.', 'state_box': {'JS 객체': '{ isbn: undefined }', '의도': 'ISBN 값 지우기'}, 'ui': {'title': '7번 도서 수정', 'count': 1, 'items': ['제목: 파이썬 입문', '기존 ISBN: 978-89-0001'], 'banner': 'ISBN 비우기 시도 중...'}, 'f12': {'focus': 'console', 'elements': "<input value=''>", 'network': '(직렬화 대기)', 'console': 'payload = { isbn: undefined }', 'application': '저장소 변화 없음'}}, {'line': 2, 'zone': 2, 'status': '⚠️ 속성 통째로 증발!', 'packet': "JSON.stringify -> '{}'", 'syntax': 'JSON 표준에는 `undefined` 자료형이 없어 `JSON.stringify`가 `isbn` 키 자체를 지워 버려요!', 'python': "결과 문자열: '{}'", 'internal': "최종 전송 본문이 빈 괄호 `{}`가 되어 FastAPI에 '수정할 필드가 0개'로 도착해요.", 'state_box': {'직렬화 결과': "'{}' (isbn 증발!)", '서버 처리': '수정 사항 없음 -> 무시!'}, 'ui': {'title': '7번 도서 수정', 'count': 1, 'items': ['제목: 파이썬 입문', 'ISBN: 978-89-0001 (안 지워짐!)'], 'banner': "❌ 버그: body가 '{}'로 전송돼 ISBN이 그대로 남음!", 'err': True}, 'f12': {'focus': 'network', 'elements': '<span>ISBN: 978-89-0001</span>', 'network': 'PATCH /books/7   200 OK\nRequest Payload: {}  <-- isbn 필드가 아예 없음!', 'console': "⚠️ JSON.stringify({ isbn: undefined }) === '{}'", 'application': '저장소 변화 없음'}}]}, 'good': {'badge': '✅ 좋은 예 · null 명시 전송으로 정확히 비우기', 'status_type': 'ok', 'code': ['const payload = { isbn: null };', 'const body = JSON.stringify(payload);', "await fetch('/books/7', {", "  method: 'PATCH',", "  headers: { 'Content-Type': 'application/json' },", '  body', '});'], 'steps': [{'line': 1, 'zone': 1, 'status': 'null 명시 객체 생성', 'packet': '{ isbn: null }', 'syntax': '비우고 싶은 칸에는 `undefined` 대신 JSON 표준 값인 `null`을 넣어요.', 'python': "payload = {'isbn': None}", 'internal': "명시적으로 '이 필드를 비우겠다'는 신호를 객체에 담았어요.", 'state_box': {'JS 객체': '{ isbn: null }', 'JSON 대응': '표준 자료형 지원'}, 'ui': {'title': '7번 도서 수정', 'count': 1, 'items': ['제목: 파이썬 입문', 'ISBN: 비우는 중...'], 'banner': ''}, 'f12': {'focus': 'console', 'elements': "<input value=''>", 'network': '(직렬화 대기)', 'console': 'payload = { isbn: null }', 'application': '저장소 변화 없음'}}, {'line': 2, 'zone': 2, 'status': 'JSON 직렬화 & PATCH', 'packet': '\'{"isbn":null}\' -> FastAPI', 'syntax': '`JSON.stringify`가 `"isbn": null`을 온전히 살려 JSON 문자열로 만들어요.', 'python': 'json.dumps({\'isbn\': None}) == \'{"isbn": null}\'', 'internal': 'FastAPI Pydantic 모델이 `isbn=None`을 정확히 수신해 DB의 ISBN 칼럼을 NULL로 비워요.', 'state_box': {'전송 본문': '\'{"isbn":null}\'', 'FastAPI 수신': 'isbn = None', '결과': '✅ 정상 비우기'}, 'ui': {'title': '7번 도서 수정', 'count': 1, 'items': ['제목: 파이썬 입문', 'ISBN: (비어 있음)'], 'banner': '✅ {"isbn":null} 전송 -> ISBN 정상 비움!', 'ok': True}, 'f12': {'focus': 'network', 'elements': '<span>ISBN: 없음</span>', 'network': 'PATCH /books/7   200 OK\nRequest Payload: {"isbn":null}', 'console': '✅ FastAPI 응답: {"id":7,"isbn":null}', 'application': '저장소 변화 없음'}}]}}, {'id': 'anim-soc-xss', 'title': '⑦ SOC 보안: 대시보드 XSS 방어', 'tag': 'SOC 보안', 'summary': '관제 화면에 외부 로그(User-Agent 등)를 띄울 때 dangerouslySetInnerHTML이 왜 치명적일까요?', 'repair': {'prompt': '🚨 SOC 경보! 공격자가 보낸 User-Agent의 HTML 태그가 관제사 브라우저에서 그대로 렌더링·실행되고 있어요!', 'chips': [{'label': 'dangerouslySetInnerHTML 제거 -> <p>{log.user_agent}</p>', 'ok': True, 'msg': '✅ 수리 완료! React 기본 `{변수}` 출력은 `<`, `>`를 안전한 문자(&lt;, &gt;)로 자동 이스케이프해 XSS를 차단해요.'}, {'label': 'div 태그를 span 태그로 바꾼다', 'ok': False, 'msg': '태그 이름과 상관없이 dangerouslySetInnerHTML을 쓰면 내부 HTML/이벤트가 그대로 DOM에 주입돼요.'}, {'label': 'CSS로 color: gray만 입힌다', 'ok': False, 'msg': '스타일만 바꿔도 DOM에 주입된 악성 태그 실행을 막을 수 없어요.'}]}, 'bad': {'badge': '❌ 나쁜 예 · dangerouslySetInnerHTML로 로그 출력 (XSS 위험!)', 'status_type': 'soc', 'code': ["// 로그의 User-Agent(외부 입력): '<b>강조</b> <img src=x ...>'", 'function AlertViewer({ log }) {', '  return (', '    <div dangerouslySetInnerHTML={{ __html: log.user_agent }} />', '  );', '}'], 'steps': [{'line': 1, 'zone': 2, 'status': '외부 로그 수신', 'packet': 'log.user_agent (비신뢰 입력)', 'syntax': '방화벽·웹 서버 로그의 User-Agent에는 공격자가 넣은 HTML 태그 문자열이 섞여 들어올 수 있어요.', 'python': "raw_ua = log['user_agent']  # 외부 비신뢰 문자열", 'internal': '서버는 이 문자열을 그대로 JSON에 담아 관제 대시보드로 내려보내요.', 'state_box': {'입력 출처': '외부 IP (203.0.113.55)', '신뢰 여부': '⚠️ 비신뢰 데이터'}, 'ui': {'title': 'SOC 경보 상세', 'count': 1, 'items': ['출발지: 203.0.113.55'], 'banner': '외부 로그 렌더링 대기...'}, 'f12': {'focus': 'network', 'elements': '(렌더 전)', 'network': 'GET /api/alerts/101   200 OK\n{"user_agent": "<b>외부태그</b>..."}', 'console': '▶ 경보 #101 수신', 'application': '관제사 세션 활성 중'}}, {'line': 4, 'zone': 3, 'status': '🚨 DOM HTML 주입 (XSS!)', 'packet': 'innerHTML 직접 삽입 -> 태그 실행!', 'syntax': '`dangerouslySetInnerHTML`은 React의 안전 이스케이프 방패를 꺼 버리고 HTML 코드를 DOM에 그대로 꽂아 넣어요!', 'python': 'Jinja2 {{ raw_ua | safe }} 와 동일한 치명적 위험', 'internal': '단순 글자가 아니라 실제 HTML 요소·이벤트 핸들러가 관제사 PC 브라우저에서 실행돼 세션 탈취(Stored XSS)로 이어질 수 있어요!', 'state_box': {'보안 등급': '🚨 HIGH (XSS)', '이스케이프': '❌ 꺼짐', '영향': '관제사 세션 노출 위험'}, 'ui': {'title': 'SOC 경보 상세', 'count': 1, 'items': ['출발지: 203.0.113.55', '렌더 결과: HTML 태그가 실제 DOM 요소로 실행됨!'], 'banner': '🚨 SOC 경보: 비신뢰 HTML이 DOM에 직접 주입됨 (XSS 위험)!', 'err': True}, 'f12': {'focus': 'elements', 'elements': '<div>\n  <b>외부태그</b>  <!-- 위험: HTML 태그가 DOM 노드로 파싱됨! -->\n</div>', 'network': 'GET /api/alerts/101   200 OK', 'console': '🚨 [SOC 감사] dangerouslySetInnerHTML에 외부 로그 직접 바인딩 금지!', 'application': '⚠️ XSS 발생 시 localStorage/세션 접근 위험'}}]}, 'good': {'badge': '✅ 좋은 예 · React 기본 {변수} 자동 이스케이프', 'status_type': 'ok', 'code': ["// 로그의 User-Agent(외부 입력): '<b>강조</b>'", 'function AlertViewer({ log }) {', '  return (', "    <p className='mono'>{log.user_agent}</p>", '  );', '}'], 'steps': [{'line': 1, 'zone': 2, 'status': '외부 로그 수신', 'packet': 'log.user_agent (비신뢰 입력)', 'syntax': '동일하게 태그 문자가 포함된 외부 로그가 대시보드에 도착했어요.', 'python': "raw_ua = log['user_agent']", 'internal': '관제 화면 컴포넌트가 이 문자열을 받아 출력 준비를 해요.', 'state_box': {'입력 출처': '외부 IP (203.0.113.55)', '출력 방식': 'React 기본 텍스트'}, 'ui': {'title': 'SOC 경보 상세', 'count': 1, 'items': ['출발지: 203.0.113.55'], 'banner': '안전 텍스트 출력 준비'}, 'f12': {'focus': 'network', 'elements': '(렌더 전)', 'network': 'GET /api/alerts/101   200 OK', 'console': '▶ 경보 #101 수신', 'application': '세션 안전'}}, {'line': 4, 'zone': 3, 'status': '✅ 자동 이스케이프 방어', 'packet': "'<b>' -> '&lt;b&gt;' 순수 글자", 'syntax': 'JSX `{log.user_agent}`는 `<`와 `>`를 순수 텍스트로 자동 치환(이스케이프)해 브라우저가 코드로 실행하지 못하게 막아요.', 'python': 'html.escape(raw_ua) 자동 적용', 'internal': '관제사는 공격자가 보낸 원본 문자열 `<b>강조</b>`를 눈으로 안전하게 확인하면서도 스크립트 실행은 100% 차단돼요!', 'state_box': {'보안 등급': '✅ 안전 (XSS 차단)', '이스케이프': '자동 적용', 'DOM 노드': '순수 Text Node'}, 'ui': {'title': 'SOC 경보 상세', 'count': 1, 'items': ['출발지: 203.0.113.55', 'User-Agent: <b>강조</b> (순수 글자 출력)'], 'banner': '✅ React 자동 이스케이프로 XSS 완벽 차단!', 'ok': True}, 'f12': {'focus': 'elements', 'elements': "<p class='mono'>&lt;b&gt;강조&lt;/b&gt;</p>  <!-- 안전: 순수 텍스트! -->", 'network': 'GET /api/alerts/101   200 OK', 'console': '✅ 안전 렌더링 완료 (HTML 실행 0건)', 'application': '관제사 세션 안전 보호'}}]}}, {'id': 'anim-soc-auth', 'title': '⑧ SOC 보안: 로그인(422) & 토큰 보관', 'tag': 'SOC · 인증', 'summary': 'FastAPI 로그인(/auth/token)에 JSON을 보내면 왜 422가 뜨고, localStorage 토큰은 왜 위험할까요?', 'repair': {'prompt': '🚨 로그인 요청이 422로 거절되고, 토큰을 localStorage에 평문 저장하는 보안 경고가 떴어요! 고쳐 보세요.', 'chips': [{'label': 'URLSearchParams(x-www-form-urlencoded) + HttpOnly 쿠키 전략', 'ok': True, 'msg': '✅ 수리 완료! FastAPI OAuth2 형식(200 OK)을 맞추고, JS가 못 읽는 HttpOnly 쿠키로 토큰 탈취 위험을 낮춰요.'}, {'label': '비밀번호를 쿼리 문자열(?password=...)로 보낸다', 'ok': False, 'msg': 'URL 쿼리에 비밀번호를 넣으면 웹 서버 접근 로그와 브라우저 히스토리에 비밀번호가 평문으로 영구 기록돼요!'}, {'label': 'localStorage 대신 window.MY_TOKEN 전역 변수 저장', 'ok': False, 'msg': '전역 변수도 XSS 발생 시 JS에서 바로 읽히고, 새로고침 시 로그인이 풀려요.'}]}, 'bad': {'badge': '❌ 나쁜 예 · JSON 전송(422) + localStorage 토큰 보관(HIGH)', 'status_type': 'soc', 'code': ["const res = await fetch('/auth/token', {", "  method: 'POST',", "  headers: { 'Content-Type': 'application/json' }, // 형식 불일치!", '  body: JSON.stringify({ username, password })', '});', 'const data = await res.json();', "localStorage.setItem('access_token', data.access_token); // HIGH 위험!"], 'steps': [{'line': 3, 'zone': 2, 'status': '🚨 422 형식 불일치!', 'packet': 'Content-Type: json -> 422 Error', 'syntax': 'FastAPI `/auth/token`은 폼 형식(`x-www-form-urlencoded`)을 기대하는데 JSON을 보냈어요!', 'python': 'OAuth2PasswordRequestForm 검증 실패 -> 422', 'internal': 'FastAPI가 `422 Unprocessable Entity` 오류를 반환하며 로그인을 거절해요.', 'state_box': {'전송 형식': 'application/json ❌', '기대 형식': 'x-www-form-urlencoded', '상태 코드': '422 오류'}, 'ui': {'title': '운영자 로그인', 'count': 0, 'items': ['계정: analyst@example.test'], 'banner': '❌ 422 오류: 로그인 요청 형식이 맞지 않음!', 'err': True}, 'f12': {'focus': 'network', 'elements': '<form>운영자 로그인</form>', 'network': 'POST /auth/token   422 Unprocessable Entity\nContent-Type: application/json', 'console': '❌ 422: field required (username, password in form body)', 'application': 'localStorage: (비어 있음)'}}, {'line': 7, 'zone': 1, 'status': '🚨 SOC 경고: localStorage', 'packet': "localStorage.setItem('access_token')", 'syntax': '설령 토큰을 받아도 `localStorage`에 넣으면 JS에서 언제든 `localStorage.getItem()`으로 읽혀요.', 'python': '브라우저 F12 Application 탭에 평문 노출', 'internal': 'XSS 취약점이 단 한 곳만 뚫려도 공격 스크립트가 토큰을 훔쳐갈 수 있어 보안 감사에서 HIGH 위험으로 분류돼요.', 'state_box': {'저장 위치': 'localStorage (JS 접근 가능)', '보안 감사': '🚨 HIGH 위험'}, 'ui': {'title': '운영자 로그인', 'count': 0, 'items': ['토큰 보관: localStorage'], 'banner': '🚨 SOC HIGH 경고: localStorage 인증 토큰 노출 위험!', 'err': True}, 'f12': {'focus': 'application', 'elements': '<form>운영자 로그인</form>', 'network': 'POST /auth/token   422 (형식 수정 필요)', 'console': '🚨 [SOC 감사] localStorage 토큰 보관 지양 -> HttpOnly 쿠키 검토', 'application': '⚠️ Local Storage:\n  access_token = eyJhbGci... (JS에서 읽기 가능 — HIGH!)'}}]}, 'good': {'badge': '✅ 좋은 예 · URLSearchParams(200 OK) + HttpOnly 쿠키', 'status_type': 'ok', 'code': ['const body = new URLSearchParams({ username, password });', "const res = await fetch('/auth/token', {", "  method: 'POST',", "  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },", "  credentials: 'include', // HttpOnly 쿠키 수신/전송 허용", '  body', '});', "if (!res.ok) throw new Error('로그인 실패');"], 'steps': [{'line': 1, 'zone': 1, 'status': '폼 데이터 인코딩', 'packet': 'username=a%40example.test&password=***', 'syntax': '`URLSearchParams`가 특수문자(`@` → `%40`)를 안전하게 URL 인코딩해요.', 'python': "urllib.parse.urlencode({'username': ..., 'password': ...})", 'internal': 'FastAPI OAuth2 로그인 규격에 100% 맞는 폼 본문이 준비됐어요.', 'state_box': {'전송 형식': 'x-www-form-urlencoded ✅', 'URL 쿼리 노출': '없음 (POST 본문)'}, 'ui': {'title': '운영자 로그인', 'count': 0, 'items': ['계정: analyst@example.test'], 'banner': '안전한 폼 본문 인코딩 완료'}, 'f12': {'focus': 'network', 'elements': '<form>운영자 로그인</form>', 'network': '준비: POST /auth/token (x-www-form-urlencoded)', 'console': '▶ 로그인 요청 전송', 'application': 'localStorage: 비어 있음 (안전)'}}, {'line': 5, 'zone': 2, 'status': '✅ 200 OK + HttpOnly 발급', 'packet': 'Set-Cookie: session=...; HttpOnly; Secure', 'syntax': '백엔드가 `200 OK`와 함께 JS가 읽을 수 없는 `HttpOnly + Secure + SameSite` 쿠키를 발급해요.', 'python': "response.set_cookie(..., httponly=True, secure=True, samesite='lax')", 'internal': '브라우저 금고(Cookie)에 자동 보관되고 JS(`document.cookie`)로는 접근 자체가 차단돼요!', 'state_box': {'HTTP 상태': '200 OK', '저장 방식': 'HttpOnly Cookie ✅', 'JS 접근': '🔒 차단됨'}, 'ui': {'title': '운영자 로그인', 'count': 1, 'items': ['로그인 완료: analyst@example.test', '세션 보호: HttpOnly + Secure'], 'banner': '✅ 로그인 성공 & 토큰 안전 격리 완료!', 'ok': True}, 'f12': {'focus': 'application', 'elements': '<span>환영합니다, analyst@example.test</span>', 'network': 'POST /auth/token   200 OK\nSet-Cookie: session=[MASKED]; HttpOnly; Secure; SameSite=Lax', 'console': '✅ 로그인 성공 (document.cookie에서 토큰 비노출 확인)', 'application': '✅ Cookies (안전):\n  session = [HttpOnly ✓ | Secure ✓ | SameSite=Lax]\nLocal Storage: (비어 있음)'}}]}}]

# ==============================================================================
# 6. 차분한 클린 다크 UI (v2.0 통합)
# ==============================================================================
HTML_PAGE = '<!DOCTYPE html>\n<html lang="ko">\n<head>\n  <meta charset="UTF-8" />\n  <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n  <title>ReactMap Studio v2.0 — React · JS 종합 사전 &amp; 동작 애니메이션</title>\n  <style>\n    :root {\n      --bg: #0d1117;\n      --surface: #151b23;\n      --surface-2: #1b2330;\n      --surface-3: #202a38;\n      --border: #273244;\n      --border-soft: #1e2736;\n      --text: #e6edf3;\n      --text-2: #a3b3c6;\n      --muted: #708299;\n\n      /* 차분한 시맨틱 컬러 (네온 발광 배제) */\n      --blue: #58a6ff;\n      --blue-bg: rgba(88, 166, 255, 0.11);\n      --sky: #79c0ff;\n      --green: #3fb950;\n      --green-bg: rgba(63, 185, 80, 0.12);\n      --amber: #d29922;\n      --amber-bg: rgba(210, 153, 34, 0.13);\n      --red: #f85149;\n      --red-bg: rgba(248, 81, 73, 0.12);\n      --purple: #a371f7;\n      --purple-bg: rgba(163, 113, 247, 0.12);\n    }\n\n    * { box-sizing: border-box; }\n    html, body {\n      margin: 0; height: 100vh; overflow: hidden;\n      display: flex; flex-direction: column;\n      background: var(--bg); color: var(--text);\n      font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif;\n      font-size: 13.5px; line-height: 1.5;\n    }\n    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "D2Coding", monospace; }\n\n    /* 스크롤바 정돈 */\n    ::-webkit-scrollbar { width: 8px; height: 8px; }\n    ::-webkit-scrollbar-track { background: transparent; }\n    ::-webkit-scrollbar-thumb { background: #263244; border-radius: 4px; }\n    ::-webkit-scrollbar-thumb:hover { background: #364761; }\n\n    /* 파이썬 번역 스위치 OFF 시 파이썬 힌트 자동 숨김 */\n    body.hide-python .py-only { display: none !important; }\n\n    /* 상단 헤더 */\n    header {\n      min-height: 52px; padding: 7px 14px; flex-shrink: 0;\n      background: #10151d; border-bottom: 1px solid var(--border);\n      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px;\n      z-index: 30;\n    }\n    .brand { display: flex; align-items: center; gap: 9px; flex-shrink: 0; }\n    .brand-mark {\n      width: 24px; height: 24px; border-radius: 6px;\n      background: var(--surface-2); border: 1px solid var(--border);\n      display: grid; place-items: center; font-size: 12px; font-weight: 700; color: var(--blue);\n    }\n    .brand-title { font-size: 14px; font-weight: 700; letter-spacing: -0.01em; white-space: nowrap; }\n    .brand-ver { font-size: 10.5px; padding: 1px 6px; border-radius: 4px; background: var(--blue-bg); color: var(--blue); font-weight: 700; }\n\n    .mode-switch {\n      display: inline-flex; flex-shrink: 0; flex-wrap: wrap;\n      background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 2px; gap: 2px;\n    }\n    .mode-btn {\n      border: none; background: transparent; color: var(--text-2);\n      padding: 5px 10px; border-radius: 6px; font-size: 12px; font-weight: 600;\n      cursor: pointer; white-space: nowrap; transition: background 0.15s, color 0.15s;\n    }\n    .mode-btn:hover { color: var(--text); }\n    .mode-btn.active { background: var(--surface-2); color: var(--text); box-shadow: inset 0 0 0 1px var(--border); }\n\n    .toolbar { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }\n    .btn {\n      background: var(--surface); border: 1px solid var(--border); color: var(--text-2);\n      padding: 5px 10px; border-radius: 7px; font-size: 12px; font-weight: 600;\n      cursor: pointer; white-space: nowrap; flex-shrink: 0; transition: all 0.15s;\n    }\n    .btn:hover { border-color: #3d4f6a; color: var(--text); background: var(--surface-2); }\n    .btn-primary { background: var(--blue-bg); border-color: rgba(88, 166, 255, 0.45); color: var(--blue); }\n    .btn-primary:hover { background: rgba(88, 166, 255, 0.18); color: #9ecbff; }\n    .btn-green { background: var(--green-bg); border-color: rgba(63, 185, 80, 0.45); color: var(--green); }\n    .btn-green:hover { background: rgba(63, 185, 80, 0.2); }\n    .btn-red { background: var(--red-bg); border-color: rgba(248, 81, 73, 0.45); color: var(--red); }\n    .btn-red:hover { background: rgba(248, 81, 73, 0.2); }\n    .btn-sm { padding: 3px 8px; font-size: 11.5px; }\n\n    /* 파이썬 번역 스위치 */\n    .py-toggle {\n      display: inline-flex; align-items: center; gap: 6px; cursor: pointer; user-select: none;\n      padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 600;\n      border: 1px solid rgba(163, 113, 247, 0.45); background: var(--purple-bg); color: var(--purple);\n      white-space: nowrap;\n    }\n    .py-toggle.off { border-color: var(--border); background: var(--surface); color: var(--muted); }\n\n    .pill {\n      display: inline-flex; align-items: center; gap: 6px;\n      font-size: 11.5px; font-weight: 600; padding: 3px 9px; border-radius: 999px;\n      border: 1px solid var(--border); background: var(--surface); color: var(--text-2); white-space: nowrap;\n    }\n    .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); }\n    .dot.demo { background: var(--amber); }\n\n    /* 서브 바 */\n    .subbar {\n      min-height: 36px; padding: 5px 14px; flex-shrink: 0;\n      background: #111720; border-bottom: 1px solid var(--border-soft);\n      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px;\n      font-size: 12px; color: var(--muted);\n    }\n    .sub-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }\n    .sub-group strong { color: var(--text); font-weight: 600; }\n    .input-sm, .select-sm {\n      background: var(--bg); border: 1px solid var(--border); color: var(--text);\n      padding: 4px 8px; border-radius: 6px; font-size: 12px; outline: none;\n    }\n    .input-sm:focus, .select-sm:focus { border-color: var(--blue); }\n\n    /* 메인 작업 공간 */\n    .workspace { display: flex; flex: 1; min-height: 0; width: 100%; position: relative; overflow: hidden; }\n    .view-panel { display: none; flex: 1; min-height: 0; width: 100%; }\n    .view-panel.active { display: flex; }\n\n    /* 공통 배지 & 카드 */\n    .badge {\n      display: inline-block; font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 5px;\n      border: 1px solid var(--border); color: var(--text-2); background: var(--surface-2); white-space: nowrap;\n    }\n    .badge.blue { color: var(--blue); background: var(--blue-bg); border-color: rgba(88,166,255,0.35); }\n    .badge.green { color: var(--green); background: var(--green-bg); border-color: rgba(63,185,80,0.35); }\n    .badge.amber { color: var(--amber); background: var(--amber-bg); border-color: rgba(210,153,34,0.35); }\n    .badge.red { color: var(--red); background: var(--red-bg); border-color: rgba(248,81,73,0.35); }\n    .badge.purple { color: var(--purple); background: var(--purple-bg); border-color: rgba(163,113,247,0.35); }\n\n    .card {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px;\n    }\n    .card-grid { display: flex; flex-direction: column; gap: 10px; }\n    .card-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }\n    .card-title { font-size: 13px; font-weight: 700; color: var(--text); }\n    .kv { font-size: 12px; color: var(--text-2); margin-top: 4px; }\n    .kv strong { color: var(--text); font-weight: 600; }\n\n    /* ======================== Explainshell 토큰 인터랙션 (아이디어 3) ======================== */\n    .tok {\n      border-bottom: 1px dashed rgba(88, 166, 255, 0.55);\n      color: #8cc4ff; border-radius: 3px; padding: 0 2px; cursor: help;\n      transition: background 0.12s;\n    }\n    .tok:hover, .tok.tok-active { background: rgba(88, 166, 255, 0.2); color: #ffffff; }\n    .tok.tok-soc { border-bottom-color: rgba(248, 81, 73, 0.75); color: #ff8c86; }\n    .tok.tok-soc:hover { background: rgba(248, 81, 73, 0.22); }\n    .tok.tok-api { border-bottom-color: rgba(63, 185, 80, 0.65); color: #7ee787; }\n    .tok.tok-api:hover { background: rgba(63, 185, 80, 0.2); }\n\n    .tok-popover {\n      position: fixed; z-index: 90; width: min(340px, 90vw);\n      background: #161e2a; border: 1px solid #394b66; border-radius: 9px;\n      padding: 11px 13px; box-shadow: 0 12px 32px rgba(0,0,0,0.65);\n      pointer-events: none; display: none;\n    }\n    .tok-popover.show { display: block; }\n    .tok-pop-title { font-size: 12.5px; font-weight: 700; color: var(--blue); margin-bottom: 4px; display:flex; justify-content:space-between; align-items:center; gap:6px; }\n    .tok-pop-line { font-size: 12px; color: var(--text-2); margin-top: 4px; }\n    .tok-pop-line strong { color: var(--text); }\n    .tok-pop-py { margin-top: 6px; padding: 4px 8px; border-radius: 5px; background: var(--purple-bg); color: var(--purple); font-size: 11.5px; }\n\n    /* ======================== MODE 1: 종합 문법 사전 (28종) ======================== */\n    .dict-sidebar {\n      width: 310px; flex-shrink: 0; border-right: 1px solid var(--border);\n      display: flex; flex-direction: column; min-height: 0; background: #10151d;\n    }\n    .dict-filter-bar {\n      padding: 10px 12px; border-bottom: 1px solid var(--border-soft);\n      display: flex; flex-direction: column; gap: 8px; background: var(--surface);\n    }\n    .cat-pills { display: flex; flex-wrap: wrap; gap: 4px; }\n    .cat-pill {\n      border: 1px solid var(--border); background: var(--bg); color: var(--text-2);\n      font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 999px; cursor: pointer;\n    }\n    .cat-pill:hover { color: var(--text); border-color: #3d4f6a; }\n    .cat-pill.active { background: var(--blue-bg); border-color: rgba(88,166,255,0.45); color: var(--blue); }\n\n    .dict-list { flex: 1; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 5px; }\n    .dict-item {\n      padding: 9px 10px; border-radius: 7px; border: 1px solid transparent;\n      background: var(--surface); cursor: pointer; transition: all 0.14s;\n    }\n    .dict-item:hover { border-color: var(--border); background: var(--surface-2); }\n    .dict-item.active { border-color: var(--blue); background: #182334; }\n    .dict-item-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }\n    .dict-num { font-size: 10.5px; color: var(--muted); font-weight: 700; }\n    .dict-item-title { font-size: 12.5px; font-weight: 700; color: var(--text); margin-top: 2px; }\n    .dict-item-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }\n\n    .dict-detail {\n      flex: 1; min-width: 0; overflow-y: auto; padding: 18px 22px 32px; background: var(--bg);\n    }\n    .dict-hero {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;\n      padding: 15px 18px; margin-bottom: 14px;\n    }\n    .dict-hero-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; }\n    .dict-hero h2 { margin: 4px 0 4px; font-size: 18px; letter-spacing: -0.01em; }\n    .callout {\n      border-radius: 8px; padding: 10px 13px; margin-top: 10px; font-size: 12.5px;\n      border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);\n    }\n    .callout strong { color: var(--text); }\n    .callout.py { border-left: 3px solid var(--purple); background: rgba(163,113,247,0.08); }\n    .callout.soc { border-left: 3px solid var(--amber); background: rgba(210,153,34,0.08); }\n\n    .code-box {\n      background: #0b0f15; border: 1px solid var(--border); border-radius: 8px; overflow: hidden;\n    }\n    .code-box-head {\n      padding: 7px 12px; background: var(--surface); border-bottom: 1px solid var(--border-soft);\n      display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 12px; font-weight: 700;\n    }\n    .code-box.bad { border-color: rgba(248, 81, 73, 0.45); }\n    .code-box.bad .code-box-head { background: rgba(248, 81, 73, 0.09); color: #ff8c86; }\n    .code-box.good { border-color: rgba(63, 185, 80, 0.45); }\n    .code-box.good .code-box-head { background: rgba(63, 185, 80, 0.09); color: #7ee787; }\n    .code-pre {\n      margin: 0; padding: 12px 14px; overflow-x: auto; font-size: 12.5px; line-height: 1.65; color: #dbe5f1;\n    }\n    .code-why {\n      padding: 9px 12px; border-top: 1px solid var(--border-soft); font-size: 12px; color: var(--text-2);\n      background: rgba(255,255,255,0.015);\n    }\n    .compare-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }\n\n    /* ======================== MODE 2: 함수 동작 애니메이션 + 수리 + 듀얼 F12 ======================== */\n    .anim-wrap {\n      flex: 1; display: flex; flex-direction: column; min-height: 0; width: 100%; overflow: hidden;\n    }\n    .anim-topbar {\n      padding: 8px 14px; background: var(--surface); border-bottom: 1px solid var(--border);\n      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px;\n      flex-shrink: 0;\n    }\n    .anim-controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }\n    .ver-toggle {\n      display: inline-flex; background: var(--bg); border: 1px solid var(--border); border-radius: 7px; padding: 2px;\n    }\n    .ver-btn {\n      border: none; background: transparent; color: var(--text-2); padding: 4px 10px;\n      border-radius: 5px; font-size: 12px; font-weight: 700; cursor: pointer;\n    }\n    .ver-btn.active-bad { background: var(--red-bg); color: #ff8c86; }\n    .ver-btn.active-good { background: var(--green-bg); color: #7ee787; }\n\n    /* 아이디어 1: 10초 미니 버그·보안 수리 체험 바 */\n    .repair-bar {\n      padding: 9px 14px; background: #141a24; border-bottom: 1px solid var(--border);\n      display: flex; flex-direction: column; gap: 7px; flex-shrink: 0;\n    }\n    .repair-bar.repaired { background: rgba(63, 185, 80, 0.08); border-bottom-color: rgba(63, 185, 80, 0.35); }\n    .repair-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }\n    .repair-prompt { font-size: 12.5px; font-weight: 600; color: var(--text); }\n    .repair-chips { display: flex; flex-wrap: wrap; gap: 6px; }\n    .repair-chip {\n      background: var(--surface); border: 1px solid var(--border); color: var(--text-2);\n      padding: 5px 10px; border-radius: 6px; font-size: 11.5px; cursor: pointer; transition: all 0.15s;\n    }\n    .repair-chip:hover { border-color: var(--blue); color: var(--text); background: var(--surface-2); }\n    .repair-chip.wrong { border-color: var(--red); background: var(--red-bg); color: #ff9f9a; }\n    .repair-chip.right { border-color: var(--green); background: var(--green-bg); color: #7ee787; font-weight: 700; }\n    .repair-feedback { font-size: 12px; color: var(--amber); }\n    .repair-feedback.ok { color: var(--green); font-weight: 600; }\n\n    /* 애니메이션 본문 2열 */\n    .anim-body {\n      flex: 1; display: grid; grid-template-columns: minmax(320px, 41%) 1fr; min-height: 0; overflow: hidden;\n    }\n    .anim-left {\n      border-right: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; background: #0f141c;\n    }\n    .anim-code-scroll { flex: 1; overflow-y: auto; padding: 10px 12px; }\n    .anim-line {\n      display: grid; grid-template-columns: 28px 1fr; gap: 8px;\n      padding: 5px 8px; border-radius: 6px; border-left: 3px solid transparent;\n      font-size: 12px; line-height: 1.55; transition: background 0.15s;\n    }\n    .anim-line.active { background: var(--blue-bg); border-left-color: var(--blue); }\n    .anim-line.active-err { background: var(--red-bg); border-left-color: var(--red); }\n    .anim-line.active-ok { background: var(--green-bg); border-left-color: var(--green); }\n    .anim-ln-no { color: var(--muted); text-align: right; user-select: none; font-size: 11px; }\n    .anim-ln-code { white-space: pre-wrap; word-break: break-word; color: #e2eaf4; }\n\n    .state-mem-box {\n      border-top: 1px solid var(--border); padding: 10px 12px; background: var(--surface); flex-shrink: 0;\n    }\n    .mem-grid { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }\n    .mem-chip {\n      background: var(--bg); border: 1px solid var(--border); border-radius: 6px;\n      padding: 4px 8px; font-size: 11.5px;\n    }\n    .mem-k { color: var(--muted); font-size: 10.5px; display: block; }\n    .mem-v { color: var(--text); font-weight: 600; }\n\n    /* 우측 무대 + 2단 해설 + 듀얼 F12 */\n    .anim-right {\n      display: flex; flex-direction: column; min-height: 0; overflow-y: auto; padding: 12px 14px 20px; gap: 10px; background: var(--bg);\n    }\n\n    /* 4구역 React 생애주기 파이프라인 무대 */\n    .stage-box {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 9px; padding: 12px 14px;\n    }\n    .stage-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; flex-wrap: wrap; }\n    .zones-grid {\n      display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; position: relative;\n    }\n    .zone-card {\n      background: var(--bg); border: 1px solid var(--border); border-radius: 8px;\n      padding: 9px 10px; text-align: center; transition: border-color 0.2s, background 0.2s;\n    }\n    .zone-card.z-active { border-color: var(--blue); background: var(--blue-bg); }\n    .zone-card.z-err { border-color: var(--red); background: var(--red-bg); }\n    .zone-card.z-ok { border-color: var(--green); background: var(--green-bg); }\n    .zone-num { font-size: 10.5px; color: var(--muted); font-weight: 700; }\n    .zone-name { font-size: 12px; font-weight: 700; color: var(--text); margin-top: 2px; }\n    .zone-sub { font-size: 10.5px; color: var(--text-2); margin-top: 2px; }\n\n    .particle-track {\n      margin-top: 10px; height: 28px; border-radius: 6px;\n      background: #0b0f15; border: 1px solid var(--border-soft);\n      position: relative; overflow: hidden; display: flex; align-items: center;\n    }\n    .particle-pill {\n      position: absolute; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700;\n      background: var(--blue-bg); border: 1px solid rgba(88,166,255,0.55); color: var(--blue);\n      white-space: nowrap; transition: left 0.45s cubic-bezier(0.22, 1, 0.36, 1);\n    }\n    .particle-pill.p-err { background: var(--red-bg); border-color: rgba(248,81,73,0.6); color: #ff8c86; }\n    .particle-pill.p-ok { background: var(--green-bg); border-color: rgba(63,185,80,0.6); color: #7ee787; }\n\n    /* 하단 2단 해설 카드 (code_anim 스타일) */\n    .explain-duo { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }\n    .explain-card {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px;\n    }\n    .explain-title { font-size: 11.5px; font-weight: 700; color: var(--blue); margin-bottom: 5px; }\n    .explain-text { font-size: 12.5px; color: var(--text); }\n\n    /* 아이디어 2: 사용자 화면 ↔ 가상 F12 개발자 도구 듀얼 시야 패널 */\n    .dual-view { display: grid; grid-template-columns: 1fr 1.15fr; gap: 10px; }\n    .browser-mock, .f12-mock {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 8px;\n      display: flex; flex-direction: column; overflow: hidden;\n    }\n    .mock-head {\n      padding: 6px 10px; background: #10151d; border-bottom: 1px solid var(--border-soft);\n      display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 11.5px; font-weight: 700;\n    }\n    .mock-body { padding: 10px 12px; font-size: 12px; flex: 1; }\n    .mock-ui-item {\n      padding: 5px 8px; border-radius: 5px; background: var(--bg); border: 1px solid var(--border-soft);\n      margin-bottom: 5px; font-size: 12px; color: var(--text);\n    }\n    .mock-banner {\n      margin-top: 6px; padding: 6px 9px; border-radius: 6px; font-size: 11.5px; font-weight: 600;\n      background: var(--blue-bg); color: var(--blue); border: 1px solid rgba(88,166,255,0.3);\n    }\n    .mock-banner.err { background: var(--red-bg); color: #ff8c86; border-color: rgba(248,81,73,0.4); }\n    .mock-banner.ok { background: var(--green-bg); color: #7ee787; border-color: rgba(63,185,80,0.4); }\n\n    .f12-tabs { display: flex; gap: 2px; background: #10151d; border-bottom: 1px solid var(--border-soft); padding: 4px 8px 0; }\n    .f12-tab {\n      border: none; background: transparent; color: var(--muted); font-size: 11px; font-weight: 700;\n      padding: 4px 8px; cursor: pointer; border-bottom: 2px solid transparent;\n    }\n    .f12-tab.active { color: var(--blue); border-bottom-color: var(--blue); }\n    .f12-pre {\n      margin: 0; padding: 10px 12px; font-size: 11.5px; line-height: 1.55; color: #dbe5f1;\n      white-space: pre-wrap; word-break: break-word; background: #0b0f15; flex: 1;\n    }\n\n    .step-dots { display: flex; gap: 5px; align-items: center; }\n    .step-dot {\n      width: 22px; height: 6px; border-radius: 999px; background: var(--border); cursor: pointer; border: none; padding: 0;\n    }\n    .step-dot.active { background: var(--blue); }\n\n    /* ======================== MODE 3: 코드 붙여넣기 해부실 ======================== */\n    .lab-left {\n      width: 44%; min-width: 300px; border-right: 1px solid var(--border);\n      display: flex; flex-direction: column; min-height: 0; background: #0f141c;\n    }\n    .lab-right { flex: 1; min-width: 320px; display: flex; flex-direction: column; min-height: 0; background: var(--bg); }\n    .panel-head {\n      padding: 9px 14px; border-bottom: 1px solid var(--border-soft);\n      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; background: var(--surface);\n    }\n    .panel-title { font-size: 12.5px; font-weight: 700; color: var(--text); white-space: nowrap; }\n    .code-editor {\n      flex: 1; width: 100%; resize: none; border: none; outline: none;\n      background: #0d1117; color: #dbe5f1; padding: 14px 16px; font-size: 12.5px; line-height: 1.65; tab-size: 2;\n    }\n    .tabs {\n      display: flex; gap: 2px; padding: 7px 14px 0; border-bottom: 1px solid var(--border);\n      background: var(--surface); overflow-x: auto; flex-shrink: 0;\n    }\n    .tab-btn {\n      border: none; background: transparent; color: var(--text-2);\n      padding: 6px 11px; font-size: 12px; font-weight: 600; cursor: pointer;\n      border-bottom: 2px solid transparent; white-space: nowrap;\n    }\n    .tab-btn:hover { color: var(--text); }\n    .tab-btn.active { color: var(--blue); border-bottom-color: var(--blue); }\n    .tab-scroll { flex: 1; overflow-y: auto; padding: 14px 16px; }\n\n    .line-list { display: flex; flex-direction: column; gap: 4px; }\n    .line-row {\n      display: grid; grid-template-columns: 32px minmax(170px, 1fr) minmax(190px, 1.05fr);\n      gap: 10px; padding: 6px 10px; border-radius: 6px; border: 1px solid transparent;\n      background: var(--surface); align-items: start;\n    }\n    .line-row:hover { border-color: var(--border); background: var(--surface-2); }\n    .line-row.flash { border-color: var(--blue); background: var(--blue-bg); }\n    .line-row.blank { opacity: 0.45; padding: 2px 10px; }\n    .ln-no { color: var(--muted); font-size: 11px; text-align: right; padding-top: 2px; user-select: none; }\n    .ln-code { font-size: 12px; color: #e2eaf4; white-space: pre-wrap; word-break: break-word; }\n    .ln-exp { font-size: 12px; color: var(--text-2); }\n    .ln-py {\n      display: inline-block; margin-top: 3px; font-size: 11px; color: var(--purple);\n      background: var(--purple-bg); padding: 1px 6px; border-radius: 4px;\n    }\n    .jump-chips { display: flex; gap: 5px; flex-wrap: wrap; margin-top: 7px; }\n    .jump-chip {\n      font-size: 11px; padding: 2px 7px; border-radius: 4px; cursor: pointer;\n      background: var(--bg); border: 1px solid var(--border); color: var(--blue);\n    }\n    .flow-list { display: flex; flex-direction: column; gap: 8px; margin-bottom: 14px; }\n    .flow-step {\n      display: flex; align-items: center; justify-content: space-between; gap: 10px;\n      padding: 9px 12px; border-radius: 8px; background: var(--surface); border: 1px solid var(--border); cursor: pointer;\n    }\n    .flow-step:hover { border-color: var(--blue); }\n    .step-num {\n      width: 22px; height: 22px; border-radius: 50%; flex-shrink: 0;\n      background: var(--blue-bg); color: var(--blue); font-size: 11.5px; font-weight: 700; display: grid; place-items: center;\n    }\n\n    /* ======================== MODE 4: 실시간 프로젝트 지도 ======================== */\n    .map-canvas-wrap { flex: 1; min-width: 0; overflow: auto; position: relative; padding: 18px 20px 28px; background: var(--bg); }\n    .map-stage { position: relative; display: flex; gap: 22px; align-items: flex-start; min-width: max-content; }\n    svg.edge-layer { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; }\n    .lane { width: 235px; flex-shrink: 0; z-index: 2; background: #11161f; border: 1px solid var(--border-soft); border-radius: 10px; padding: 10px; }\n    .lane-head { display: flex; align-items: center; justify-content: space-between; padding: 2px 4px 10px; border-bottom: 1px solid var(--border-soft); margin-bottom: 10px; }\n    .lane-title { font-size: 12px; font-weight: 700; color: var(--text); }\n    .lane-sub { font-size: 11px; color: var(--muted); }\n    .lane-cards { display: flex; flex-direction: column; gap: 10px; }\n    .node-card {\n      background: var(--surface); border: 1px solid var(--border); border-radius: 8px;\n      padding: 10px 11px; cursor: pointer; position: relative; transition: border-color 0.15s, opacity 0.15s;\n    }\n    .node-card:hover { border-color: #465a78; background: var(--surface-2); }\n    .node-card.selected { border-color: var(--blue); background: #192434; }\n    .node-card.connected { border-color: var(--green); }\n    .node-card.dimmed { opacity: 0.28; }\n    .node-card.lane-backend { border-left: 3px solid var(--purple); }\n    .node-card.lane-entry { border-left: 3px solid var(--blue); }\n    .node-card.lane-page { border-left: 3px solid var(--sky); }\n    .node-card.lane-component { border-left: 3px solid var(--green); }\n    .node-card.lane-api { border-left: 3px solid var(--amber); }\n    .node-name { font-size: 13px; font-weight: 700; color: var(--text); word-break: break-all; }\n    .node-path { font-size: 10.5px; color: var(--muted); margin-top: 1px; word-break: break-all; }\n    .node-tags { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 7px; }\n    .mini-tag { font-size: 10px; padding: 1px 6px; border-radius: 4px; background: var(--bg); border: 1px solid var(--border-soft); color: var(--text-2); }\n    .mini-tag.api { color: var(--amber); border-color: rgba(210,153,34,0.35); }\n    .mini-tag.hook { color: var(--blue); border-color: rgba(88,166,255,0.35); }\n    .mini-tag.warn { color: var(--red); border-color: rgba(248,81,73,0.45); background: var(--red-bg); }\n    .mini-tag.route { color: var(--purple); border-color: rgba(163,113,247,0.4); }\n\n    aside.drawer {\n      width: 460px; flex-shrink: 0; border-left: 1px solid var(--border);\n      background: #10151d; display: flex; flex-direction: column; min-height: 0; z-index: 20;\n    }\n    aside.drawer.closed { display: none; }\n\n    /* 모달 */\n    .modal-backdrop {\n      position: fixed; inset: 0; background: rgba(0,0,0,0.65); z-index: 60;\n      display: none; align-items: center; justify-content: center; padding: 16px;\n    }\n    .modal-backdrop.open { display: flex; }\n    .modal { width: min(520px, 95vw); background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; }\n    .modal h3 { margin: 0 0 6px; font-size: 15px; }\n    .modal p { margin: 0 0 12px; font-size: 12.5px; color: var(--text-2); }\n    .field { margin-bottom: 12px; }\n    .field label { display: block; font-size: 12px; font-weight: 600; color: var(--text-2); margin-bottom: 4px; }\n    .field input { width: 100%; padding: 8px 10px; background: var(--bg); border: 1px solid var(--border); color: var(--text); border-radius: 6px; font-size: 12.5px; }\n\n    /* 반응형 (작은 노트북 대응) */\n    @media (max-width: 1180px) {\n      .compare-grid, .explain-duo, .dual-view { grid-template-columns: 1fr; }\n      .anim-body { grid-template-columns: 1fr; overflow-y: auto; }\n      .anim-left { border-right: none; border-bottom: 1px solid var(--border); max-height: 360px; }\n      aside.drawer { position: absolute; right: 0; top: 0; bottom: 0; width: min(440px, 92vw); box-shadow: -8px 0 28px rgba(0,0,0,0.55); }\n      .dict-sidebar { width: 250px; }\n      .line-row { grid-template-columns: 28px 1fr; }\n      .ln-exp { grid-column: 2; border-top: 1px dashed var(--border-soft); padding-top: 4px; }\n    }\n    @media (max-width: 820px) {\n      .view-panel.active#viewDict { flex-direction: column; }\n      .dict-sidebar { width: 100%; height: 220px; border-right: none; border-bottom: 1px solid var(--border); }\n      .view-panel.active#viewLab { flex-direction: column; }\n      .lab-left { width: 100%; height: 40%; border-right: none; border-bottom: 1px solid var(--border); }\n      .zones-grid { grid-template-columns: repeat(2, 1fr); }\n    }\n  </style>\n</head>\n<body>\n  <header>\n    <div class="brand">\n      <div class="brand-mark">R</div>\n      <div class="brand-title">ReactMap Studio</div>\n      <span class="brand-ver">v2.0</span>\n    </div>\n\n    <div class="mode-switch">\n      <button class="mode-btn active" id="btnModeDict" onclick="switchMode(\'dict\')">📖 종합 문법 사전 (28)</button>\n      <button class="mode-btn" id="btnModeAnim" onclick="switchMode(\'anim\')">🎬 동작 애니메이션 · 수리</button>\n      <button class="mode-btn server-only" id="btnModeLab" onclick="switchMode(\'lab\')">✏️ 코드 해부실</button>\n      <button class="mode-btn server-only" id="btnModeMap" onclick="switchMode(\'map\')">📂 React·FastAPI 지도</button>\n    </div>\n\n    <div class="toolbar">\n      <button class="py-toggle" id="pyToggleBtn" onclick="togglePythonHints()" title="파이썬(Python) 비교 보조바퀴 켜기/끄기">🐍 파이썬 번역 ON</button>\n      <span class="pill server-only" id="watchPill"><span class="dot demo" id="watchDot"></span><span id="watchText">내장 데모</span></span>\n      <button class="btn server-only" onclick="openFolderModal()">📁 폴더 연결</button>\n    </div>\n  </header>\n\n  <div class="subbar">\n    <div class="sub-group" id="subLeft"></div>\n    <div class="sub-group" id="subRight"></div>\n  </div>\n\n  <div class="workspace">\n    <!-- ==================== MODE 1: 종합 문법 사전 (28종) ==================== -->\n    <section class="view-panel active" id="viewDict">\n      <aside class="dict-sidebar">\n        <div class="dict-filter-bar">\n          <input id="dictSearch" class="input-sm" placeholder="문법·키워드 검색 (예: useState, 204, XSS)..." oninput="renderDictList()" />\n          <div class="cat-pills" id="dictCatPills"></div>\n        </div>\n        <div class="dict-list" id="dictList"></div>\n      </aside>\n      <main class="dict-detail" id="dictDetail"></main>\n    </section>\n\n    <!-- ==================== MODE 2: 함수 동작 애니메이션 + 10초 수리 + 듀얼 F12 ==================== -->\n    <section class="view-panel" id="viewAnim">\n      <div class="anim-wrap">\n        <div class="anim-topbar">\n          <div class="anim-controls">\n            <select id="animSelect" class="select-sm" onchange="selectAnimScenario(this.value)"></select>\n            <div class="ver-toggle">\n              <button class="ver-btn active-bad" id="btnVerBad" onclick="setAnimVariant(\'bad\')">❌ 나쁜 예</button>\n              <button class="ver-btn" id="btnVerGood" onclick="setAnimVariant(\'good\')">✅ 좋은 예</button>\n            </div>\n          </div>\n          <div class="anim-controls">\n            <button class="btn btn-sm" onclick="animReset()">⏮ 처음</button>\n            <button class="btn btn-sm" onclick="animPrev()">◀ 이전</button>\n            <button class="btn btn-sm btn-primary" id="btnAnimPlay" onclick="toggleAnimPlay()">▶ 자동 재생</button>\n            <button class="btn btn-sm" onclick="animNext()">다음 ▶</button>\n            <select id="animSpeed" class="select-sm" onchange="restartPlayIfRunning()">\n              <option value="2400">입문 속도 (2.4초)</option>\n              <option value="1400" selected>보통 속도 (1.4초)</option>\n              <option value="800">빠른 속도 (0.8초)</option>\n            </select>\n            <div class="step-dots" id="stepDots"></div>\n          </div>\n        </div>\n\n        <!-- 아이디어 1: 10초 미니 버그·보안 수리 체험 -->\n        <div class="repair-bar" id="repairBar"></div>\n\n        <div class="anim-body">\n          <!-- 좌측: 줄 하이라이트 코드 + 실시간 메모리/상태 상자 -->\n          <div class="anim-left">\n            <div class="panel-head">\n              <span class="panel-title" id="animCodeBadge">코드 실행 추적</span>\n              <span style="font-size:11px; color:var(--muted);">밑줄 친 기호에 마우스를 올려 보세요</span>\n            </div>\n            <div class="anim-code-scroll" id="animCodeList"></div>\n            <div class="state-mem-box">\n              <div style="font-size:11.5px; font-weight:700; color:var(--text-2);">📦 실시간 메모리 · 상태 상자</div>\n              <div class="mem-grid" id="animMemGrid"></div>\n            </div>\n          </div>\n\n          <!-- 우측: 4구역 파이프라인 + 2단 해설 + 사용자화면/가상 F12 듀얼 뷰 -->\n          <div class="anim-right">\n            <div class="stage-box">\n              <div class="stage-head">\n                <span style="font-size:12.5px; font-weight:700;">React 4단계 실행 파이프라인</span>\n                <span class="badge blue" id="animStatusBadge">준비</span>\n              </div>\n              <div class="zones-grid" id="zonesGrid">\n                <div class="zone-card" data-z="0"><div class="zone-num">ZONE 1</div><div class="zone-name">이벤트 · 진입</div><div class="zone-sub">클릭 / 폼 / 마운트</div></div>\n                <div class="zone-card" data-z="1"><div class="zone-num">ZONE 2</div><div class="zone-name">상태 · 훅</div><div class="zone-sub">useState / Effect</div></div>\n                <div class="zone-card" data-z="2"><div class="zone-num">ZONE 3</div><div class="zone-name">FastAPI 통신</div><div class="zone-sub">fetch · JSON · HTTP</div></div>\n                <div class="zone-card" data-z="3"><div class="zone-num">ZONE 4</div><div class="zone-name">화면(DOM) 갱신</div><div class="zone-sub">React 자동 렌더링</div></div>\n              </div>\n              <div class="particle-track">\n                <div class="particle-pill mono" id="particlePill" style="left: 2%;">대기 중</div>\n              </div>\n            </div>\n\n            <!-- 2단 동시 해설 카드 -->\n            <div class="explain-duo">\n              <div class="explain-card">\n                <div class="explain-title">🔤 지금 줄의 문법 풀이</div>\n                <div class="explain-text" id="expSyntax"></div>\n                <div class="py-only mono" id="expPython" style="margin-top:6px; font-size:11.5px; color:var(--purple); background:var(--purple-bg); padding:4px 8px; border-radius:5px;"></div>\n              </div>\n              <div class="explain-card">\n                <div class="explain-title">⚙️ 이 순간 내부에서 벌어지는 일</div>\n                <div class="explain-text" id="expInternal"></div>\n              </div>\n            </div>\n\n            <!-- 아이디어 2: 사용자 화면 ↔ 가상 F12 개발자 도구 듀얼 시야 -->\n            <div class="dual-view">\n              <div class="browser-mock">\n                <div class="mock-head">\n                  <span>🖥️ 사용자 브라우저 화면 (미니 프리뷰)</span>\n                  <span class="mono" style="color:var(--muted); font-weight:400;">localhost:5173</span>\n                </div>\n                <div class="mock-body" id="mockUiBody"></div>\n              </div>\n\n              <div class="f12-mock">\n                <div class="mock-head">\n                  <span>🛠️ 가상 F12 개발자 도구</span>\n                  <span style="font-size:10.5px; color:var(--muted); font-weight:400;">단계별 자동 포커스</span>\n                </div>\n                <div class="f12-tabs" id="f12Tabs">\n                  <button class="f12-tab active" data-ftab="elements" onclick="selectF12Tab(\'elements\')">Elements</button>\n                  <button class="f12-tab" data-ftab="network" onclick="selectF12Tab(\'network\')">Network</button>\n                  <button class="f12-tab" data-ftab="console" onclick="selectF12Tab(\'console\')">Console</button>\n                  <button class="f12-tab" data-ftab="application" onclick="selectF12Tab(\'application\')">Application</button>\n                </div>\n                <pre class="f12-pre mono" id="f12Body"></pre>\n              </div>\n            </div>\n          </div>\n        </div>\n      </div>\n    </section>\n\n    <!-- ==================== MODE 3: 코드 붙여넣기 해부실 ==================== -->\n    <section class="view-panel" id="viewLab">\n      <div class="lab-left">\n        <div class="panel-head">\n          <span class="panel-title">JS / JSX 코드 입력</span>\n          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">\n            <select class="select-sm" id="presetSelect" onchange="applyPreset(this.value)"></select>\n            <button class="btn btn-primary" onclick="runLabAnalyze()">해부하기</button>\n          </div>\n        </div>\n        <textarea id="labCode" class="code-editor mono" spellcheck="false" placeholder="여기에 교안의 JavaScript 또는 React(JSX) 코드를 붙여넣고 [해부하기]를 누르세요."></textarea>\n      </div>\n      <div class="lab-right">\n        <div class="tabs" id="labTabs">\n          <button class="tab-btn active" data-tab="lines" onclick="switchLabTab(\'lines\')">📋 한 줄씩 해석</button>\n          <button class="tab-btn" data-tab="vocab" onclick="switchLabTab(\'vocab\')">🔤 단어 · 파이썬 비교</button>\n          <button class="tab-btn" data-tab="whatif" onclick="switchLabTab(\'whatif\')">🧠 동작 원리 · What-If</button>\n          <button class="tab-btn" data-tab="audit" onclick="switchLabTab(\'audit\')">🛡️ 실행 흐름 · 보안 점검</button>\n        </div>\n        <div class="tab-scroll" id="labContent"></div>\n      </div>\n    </section>\n\n    <!-- ==================== MODE 4: React · FastAPI 실시간 지도 ==================== -->\n    <section class="view-panel" id="viewMap">\n      <div class="map-canvas-wrap" id="mapWrap">\n        <div class="map-stage" id="mapStage">\n          <svg class="edge-layer" id="edgeLayer"></svg>\n        </div>\n      </div>\n      <aside class="drawer closed" id="mapDrawer">\n        <div class="panel-head">\n          <div>\n            <div class="panel-title" id="drawerTitle">파일을 선택해 주세요</div>\n            <div class="mono" style="font-size:11px; color:var(--muted);" id="drawerPath">지도에서 블록을 클릭하면 상세 해부가 열립니다.</div>\n          </div>\n          <button class="btn btn-sm" onclick="closeDrawer()">닫기</button>\n        </div>\n        <div class="tabs" id="drawerTabs">\n          <button class="tab-btn active" data-tab="overview" onclick="switchDrawerTab(\'overview\')">요약 · 연결</button>\n          <button class="tab-btn" data-tab="lines" onclick="switchDrawerTab(\'lines\')">줄별 주석</button>\n          <button class="tab-btn" data-tab="vocab" onclick="switchDrawerTab(\'vocab\')">단어 · 원리</button>\n          <button class="tab-btn" data-tab="audit" onclick="switchDrawerTab(\'audit\')">보안 · 점검</button>\n        </div>\n        <div class="tab-scroll" id="drawerContent"></div>\n      </aside>\n    </section>\n  </div>\n\n  <!-- Explainshell 토큰 말풍선 (아이디어 3) -->\n  <div class="tok-popover" id="tokPopover"></div>\n\n  <!-- 폴더 연결 모달 -->\n  <div class="modal-backdrop" id="folderModal">\n    <div class="modal">\n      <h3>로컬 React · FastAPI 폴더 연결</h3>\n      <p>React 프로젝트 폴더를 연결하면 저장할 때마다 지도가 자동 갱신됩니다. 기존 FastAPI 폴더도 함께 넣으면 API 호출과 백엔드 라우터가 선으로 연결됩니다.</p>\n      <div class="field">\n        <label>React 프론트엔드 폴더 경로 (비우면 내장 데모 프로젝트 사용)</label>\n        <input id="inpReactDir" class="mono" placeholder="예: C:\\Users\\user\\projects\\book-web  또는  ~/projects/book-web" />\n      </div>\n      <div class="field">\n        <label>FastAPI 백엔드 폴더 경로 (선택 사항 — 풀스택 API 연결용)</label>\n        <input id="inpFastapiDir" class="mono" placeholder="예: C:\\Users\\user\\projects\\book-api  또는  ~/projects/book-api" />\n      </div>\n      <div id="folderMsg" style="font-size:12px; color:var(--red); margin-bottom:10px;"></div>\n      <div style="display:flex; justify-content:space-between; gap:8px;">\n        <button class="btn" onclick="resetDemoProject()">내장 데모로 돌아가기</button>\n        <div style="display:flex; gap:8px;">\n          <button class="btn" onclick="closeFolderModal()">취소</button>\n          <button class="btn btn-primary" onclick="saveFolders()">연결 적용</button>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <script>\n    const IS_STANDALONE = __IS_STANDALONE__;\n    const TOKEN_GLOSSARY = __TOKEN_GLOSSARY_JSON__;\n    const DICT_ITEMS = __DICT_ITEMS_JSON__;\n    const ANIM_SCENARIOS = __ANIM_SCENARIOS_JSON__;\n    const PRESETS = __PRESETS_JSON__;\n\n    const DICT_PARTS = [\n      { id: \'all\',   label: \'전체 (28)\' },\n      { id: \'js\',    label: \'모던 JS (7)\' },\n      { id: \'jsx\',   label: \'JSX·컴포넌트 (5)\' },\n      { id: \'state\', label: \'State·이벤트 (5)\' },\n      { id: \'hooks\', label: \'Hooks (5)\' },\n      { id: \'api\',   label: \'FastAPI (4)\' },\n      { id: \'soc\',   label: \'SOC 보안 (2)\' }\n    ];\n\n    const LANES = [\n      { id: \'entry\',     title: \'① 진입점 (Entry)\',        sub: \'main / App\' },\n      { id: \'page\',      title: \'② 페이지 (Pages)\',        sub: \'화면 단위\' },\n      { id: \'component\', title: \'③ UI 부품 (Components)\',  sub: \'재사용 블록\' },\n      { id: \'api\',       title: \'④ API · 훅 · 유틸\',       sub: \'fetch / 통신\' },\n      { id: \'backend\',   title: \'⑤ FastAPI 백엔드\',        sub: \'Python 라우터\' }\n    ];\n\n    let currentMode = \'dict\';\n    let showPython = true;\n\n    let dictCategory = \'all\';\n    let selectedDictId = DICT_ITEMS[0].id;\n\n    let currentAnimId = ANIM_SCENARIOS[0].id;\n    let currentAnimVariant = \'bad\';\n    let currentAnimStep = 0;\n    let animTimer = null;\n    let currentF12Tab = \'elements\';\n    let repairState = {};\n\n    let currentLabTab = \'lines\';\n    let currentDrawerTab = \'overview\';\n    let labResult = null;\n    let workspaceData = null;\n    let selectedNodeId = null;\n    let mapFilterQuery = \'\';\n    let onlyApiFlow = false;\n    let lastSignature = \'\';\n\n    function esc(s) {\n      return String(s ?? \'\').replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\').replace(/>/g,\'&gt;\').replace(/"/g,\'&quot;\');\n    }\n\n    // ==================== 아이디어 3: Explainshell 토큰 하이라이터 & 말풍선 ====================\n    const TOKEN_KEYS_SORTED = Object.keys(TOKEN_GLOSSARY).sort((a, b) => b.length - a.length);\n    const TOKEN_REGEX = new RegExp(\n      \'(\' + TOKEN_KEYS_SORTED.map(k => {\n        const escaped = k.replace(/[.*+?^${}()|[\\]\\\\]/g, \'\\\\$&\');\n        return /^[A-Za-z]/.test(k) && /[A-Za-z]$/.test(k) ? `\\\\b${escaped}\\\\b` : escaped;\n      }).join(\'|\') + \')\',\n      \'g\'\n    );\n\n    function highlightTokens(rawCode) {\n      const src = String(rawCode ?? \'\');\n      let out = \'\';\n      let lastIdx = 0;\n      TOKEN_REGEX.lastIndex = 0;\n      let m;\n      while ((m = TOKEN_REGEX.exec(src)) !== null) {\n        if (m.index > lastIdx) out += esc(src.slice(lastIdx, m.index));\n        const tok = m[0];\n        const info = TOKEN_GLOSSARY[tok];\n        if (info) {\n          const extraCls = info.cat === \'SOC 보안\' ? \' tok-soc\' : info.cat === \'HTTP/API\' ? \' tok-api\' : \'\';\n          out += `<span class="tok${extraCls}" data-tok="${esc(tok)}">${esc(tok)}</span>`;\n        } else {\n          out += esc(tok);\n        }\n        lastIdx = m.index + tok.length;\n      }\n      if (lastIdx < src.length) out += esc(src.slice(lastIdx));\n      return out;\n    }\n\n    const popoverEl = document.getElementById(\'tokPopover\');\n    document.addEventListener(\'mouseover\', (e) => {\n      const tok = e.target.closest(\'.tok\');\n      if (!tok) return;\n      showTokenPopover(tok.dataset.tok, e.clientX, e.clientY);\n    });\n    document.addEventListener(\'mousemove\', (e) => {\n      if (popoverEl.classList.contains(\'show\')) {\n        positionPopover(e.clientX, e.clientY);\n      }\n    });\n    document.addEventListener(\'mouseout\', (e) => {\n      if (e.target.closest(\'.tok\')) {\n        popoverEl.classList.remove(\'show\');\n      }\n    });\n    document.addEventListener(\'click\', (e) => {\n      const tok = e.target.closest(\'.tok\');\n      if (tok) {\n        showTokenPopover(tok.dataset.tok, e.clientX, e.clientY);\n      } else {\n        popoverEl.classList.remove(\'show\');\n      }\n    });\n\n    function showTokenPopover(key, x, y) {\n      const info = TOKEN_GLOSSARY[key];\n      if (!info) return;\n      const cls = info.cat === \'SOC 보안\' ? \'red\' : info.cat === \'HTTP/API\' ? \'green\' : info.cat === \'React 핵심\' ? \'blue\' : \'amber\';\n      popoverEl.innerHTML = `\n        <div class="tok-pop-title">\n          <span class="mono">${esc(info.label)}</span>\n          <span class="badge ${cls}">${esc(info.cat)}</span>\n        </div>\n        <div class="tok-pop-line"><strong>뜻:</strong> ${esc(info.plain)}</div>\n        <div class="tok-pop-line"><strong>비유:</strong> ${esc(info.analogy)}</div>\n        ${showPython ? `<div class="tok-pop-py mono">🐍 Python 비교: ${esc(info.python)}</div>` : \'\'}\n      `;\n      popoverEl.classList.add(\'show\');\n      positionPopover(x, y);\n    }\n\n    function positionPopover(x, y) {\n      const w = popoverEl.offsetWidth || 320;\n      const h = popoverEl.offsetHeight || 130;\n      let left = x + 14;\n      let top = y + 16;\n      if (left + w > window.innerWidth - 12) left = Math.max(10, x - w - 14);\n      if (top + h > window.innerHeight - 12) top = Math.max(10, y - h - 14);\n      popoverEl.style.left = left + \'px\';\n      popoverEl.style.top = top + \'px\';\n    }\n\n    function togglePythonHints() {\n      showPython = !showPython;\n      document.body.classList.toggle(\'hide-python\', !showPython);\n      const btn = document.getElementById(\'pyToggleBtn\');\n      btn.classList.toggle(\'off\', !showPython);\n      btn.textContent = showPython ? \'🐍 파이썬 번역 ON\' : \'🐍 파이썬 번역 OFF\';\n    }\n\n    function copyText(btn, text) {\n      navigator.clipboard.writeText(text).then(() => {\n        const prev = btn.textContent;\n        btn.textContent = \'복사됨 ✓\';\n        setTimeout(() => { btn.textContent = prev; }, 1100);\n      }).catch(() => {});\n    }\n\n    // ==================== 초기화 ====================\n    (function init() {\n      if (IS_STANDALONE) {\n        document.querySelectorAll(\'.server-only\').forEach(el => el.style.display = \'none\');\n      }\n\n      renderDictPills();\n      renderDictList();\n      renderDictDetail();\n\n      const aSel = document.getElementById(\'animSelect\');\n      ANIM_SCENARIOS.forEach(sc => {\n        const opt = document.createElement(\'option\');\n        opt.value = sc.id;\n        opt.textContent = `${sc.title} (${sc.tag})`;\n        aSel.appendChild(opt);\n      });\n      renderAnimAll();\n\n      if (!IS_STANDALONE) {\n        const pSel = document.getElementById(\'presetSelect\');\n        PRESETS.forEach(p => {\n          const opt = document.createElement(\'option\');\n          opt.value = p.id;\n          opt.textContent = p.label;\n          pSel.appendChild(opt);\n        });\n        applyPreset(PRESETS[0].id);\n        loadWorkspace(true);\n        setInterval(() => pollWorkspace(), 2500);\n      }\n\n      renderSubbar();\n      window.addEventListener(\'resize\', () => { if (currentMode === \'map\') drawEdges(); });\n    })();\n\n    function switchMode(mode) {\n      stopAnimPlay();\n      currentMode = mode;\n      [\'dict\', \'anim\', \'lab\', \'map\'].forEach(m => {\n        const b = document.getElementById(\'btnMode\' + m.charAt(0).toUpperCase() + m.slice(1));\n        const v = document.getElementById(\'view\' + m.charAt(0).toUpperCase() + m.slice(1));\n        if (b) b.classList.toggle(\'active\', m === mode);\n        if (v) v.classList.toggle(\'active\', m === mode);\n      });\n      renderSubbar();\n      if (mode === \'map\') requestAnimationFrame(() => drawEdges());\n    }\n\n    function renderSubbar() {\n      const left = document.getElementById(\'subLeft\');\n      const right = document.getElementById(\'subRight\');\n      if (currentMode === \'dict\') {\n        left.innerHTML = `<span>총 <strong>28개</strong> 핵심 문법 · <strong>기본 작성법 / ❌ 나쁜 예 / ✅ 좋은 예</strong> 비교</span>`;\n        right.innerHTML = `<span>💡 코드 속 <strong>밑줄 친 기호</strong>에 마우스를 올리면 즉석 구문 해설이 뜹니다</span>`;\n      } else if (currentMode === \'anim\') {\n        const sc = ANIM_SCENARIOS.find(s => s.id === currentAnimId);\n        left.innerHTML = `<span>${sc ? esc(sc.summary) : \'\'}</span>`;\n        right.innerHTML = `<span>4단계 파이프라인 · <strong>10초 미니 수리</strong> · <strong>화면 ↔ 가상 F12</strong> 듀얼 시야</span>`;\n      } else if (currentMode === \'lab\') {\n        const score = labResult ? labResult.health_score : \'-\';\n        const voc = labResult ? labResult.vocab.length : 0;\n        const aud = labResult ? labResult.audits.length : 0;\n        left.innerHTML = `<span>교안의 JS/JSX 코드를 자유롭게 붙여넣어 줄별 원리·보안 점검을 확인하세요.</span>`;\n        right.innerHTML = `<span>문법 <strong>${voc}개</strong></span><span>점검 <strong>${aud}건</strong></span><span>건강도 <strong>${score}점</strong></span>`;\n      } else if (workspaceData) {\n        const st = workspaceData.stats;\n        left.innerHTML = `\n          <span>React <strong>${st.react_files}</strong></span>\n          <span>FastAPI <strong>${st.backend_routers}</strong></span>\n          <span>풀스택 연결 <strong>${st.fullstack_links}</strong></span>\n          <span>경고 <strong style="color:${st.high_audits ? \'var(--red)\' : \'var(--green)\'}">${st.high_audits} HIGH / ${st.med_audits} MED</strong></span>\n        `;\n        right.innerHTML = `\n          <input class="input-sm" style="width:145px;" placeholder="파일·훅·API 검색..." value="${esc(mapFilterQuery)}" oninput="mapFilterQuery=this.value; renderMap();" />\n          <label style="display:inline-flex; align-items:center; gap:5px; cursor:pointer; color:var(--text-2);">\n            <input type="checkbox" ${onlyApiFlow ? \'checked\' : \'\'} onchange="onlyApiFlow=this.checked; renderMap();" />\n            FastAPI 연결만\n          </label>\n        `;\n      }\n    }\n\n    // ==================== MODE 1: 종합 문법 사전 (28종) ====================\n    function renderDictPills() {\n      const box = document.getElementById(\'dictCatPills\');\n      box.innerHTML = DICT_PARTS.map(p => `\n        <button class="cat-pill ${dictCategory === p.id ? \'active\' : \'\'}" onclick="dictCategory=\'${p.id}\'; renderDictPills(); renderDictList();">${esc(p.label)}</button>\n      `).join(\'\');\n    }\n\n    function renderDictList() {\n      const q = (document.getElementById(\'dictSearch\').value || \'\').trim().toLowerCase();\n      const filtered = DICT_ITEMS.filter(it => {\n        if (dictCategory !== \'all\' && it.part !== dictCategory) return false;\n        if (q) {\n          const hay = (it.num + \' \' + it.title + \' \' + it.subtitle + \' \' + it.basic + \' \' + it.good + \' \' + it.soc).toLowerCase();\n          if (!hay.includes(q)) return false;\n        }\n        return true;\n      });\n      const box = document.getElementById(\'dictList\');\n      if (!filtered.length) {\n        box.innerHTML = `<div style="padding:14px; color:var(--muted); font-size:12px;">검색 결과가 없습니다.</div>`;\n        return;\n      }\n      box.innerHTML = filtered.map(it => {\n        const bCls = it.part === \'soc\' ? \'red\' : it.part === \'api\' ? \'green\' : it.part === \'hooks\' ? \'purple\' : it.part === \'js\' ? \'amber\' : \'blue\';\n        return `\n          <div class="dict-item ${it.id === selectedDictId ? \'active\' : \'\'}" onclick="selectDictItem(\'${it.id}\')">\n            <div class="dict-item-top">\n              <span class="dict-num mono">#${it.num}</span>\n              <span class="badge ${bCls}">${esc(it.part_label.split(\'·\')[1] || it.part_label)}</span>\n            </div>\n            <div class="dict-item-title">${esc(it.title)}</div>\n            <div class="dict-item-sub">${esc(it.subtitle)}</div>\n          </div>\n        `;\n      }).join(\'\');\n    }\n\n    function selectDictItem(id) {\n      selectedDictId = id;\n      renderDictList();\n      renderDictDetail();\n    }\n\n    function renderDictDetail() {\n      const it = DICT_ITEMS.find(x => x.id === selectedDictId) || DICT_ITEMS[0];\n      const el = document.getElementById(\'dictDetail\');\n      const labBtn = !IS_STANDALONE\n        ? `<button class="btn btn-sm" onclick="sendDictToLab(\'${it.id}\')">✏️ 해부실에서 줄별 분석</button>`\n        : \'\';\n\n      el.innerHTML = `\n        <div class="dict-hero">\n          <div class="dict-hero-top">\n            <div>\n              <span class="badge blue">${esc(it.part_label)}</span>\n              <span class="badge mono" style="margin-left:4px;">#${it.num} / 28</span>\n              <h2>${esc(it.title)}</h2>\n              <div style="font-size:13px; color:var(--text-2);">${esc(it.subtitle)}</div>\n            </div>\n            <div style="display:flex; gap:6px; flex-wrap:wrap;">\n              <button class="btn btn-primary btn-sm" onclick="openAnimFromDict(\'${it.anim_id}\')">▶ 동작 애니메이션 보기</button>\n              ${labBtn}\n            </div>\n          </div>\n\n          <div class="callout">\n            <strong>💡 일상 비유:</strong> ${esc(it.analogy)}\n          </div>\n          <div class="callout py py-only">\n            <strong>🐍 파이썬(Python)과 비교:</strong> ${esc(it.python)}\n          </div>\n        </div>\n\n        <div class="code-box">\n          <div class="code-box-head">\n            <span>① 기본 작성법 (가장 짧은 핵심 문법)</span>\n            <button class="btn btn-sm" onclick="copyText(this, DICT_ITEMS.find(x=>x.id===\'${it.id}\').basic)">복사</button>\n          </div>\n          <pre class="code-pre mono">${highlightTokens(it.basic)}</pre>\n        </div>\n\n        <div class="compare-grid">\n          <div class="code-box bad">\n            <div class="code-box-head">\n              <span>② ❌ 나쁜 예시 (자주 하는 실수)</span>\n              <button class="btn btn-sm" onclick="copyText(this, DICT_ITEMS.find(x=>x.id===\'${it.id}\').bad)">복사</button>\n            </div>\n            <pre class="code-pre mono">${highlightTokens(it.bad)}</pre>\n            <div class="code-why"><strong>왜 망가지나요?</strong> ${esc(it.bad_why)}</div>\n          </div>\n\n          <div class="code-box good">\n            <div class="code-box-head">\n              <span>③ ✅ 좋은 예시 (실무 개선판)</span>\n              <button class="btn btn-sm" onclick="copyText(this, DICT_ITEMS.find(x=>x.id===\'${it.id}\').good)">복사</button>\n            </div>\n            <pre class="code-pre mono">${highlightTokens(it.good)}</pre>\n            <div class="code-why"><strong>왜 좋은가요?</strong> ${esc(it.good_why)}</div>\n          </div>\n        </div>\n\n        <div class="callout soc" style="margin-top:12px;">\n          <strong>🛡️ 보안 관제(SOC) · 실무 주의점:</strong> ${esc(it.soc)}\n        </div>\n      `;\n    }\n\n    function openAnimFromDict(animId) {\n      currentAnimId = animId || ANIM_SCENARIOS[0].id;\n      document.getElementById(\'animSelect\').value = currentAnimId;\n      currentAnimVariant = \'bad\';\n      currentAnimStep = 0;\n      switchMode(\'anim\');\n      renderAnimAll();\n    }\n\n    function sendDictToLab(dictId) {\n      const it = DICT_ITEMS.find(x => x.id === dictId);\n      if (!it) return;\n      document.getElementById(\'labCode\').value = it.good;\n      switchMode(\'lab\');\n      runLabAnalyze(`dict_${it.num}.jsx`);\n    }\n\n    // ==================== MODE 2: 함수 동작 애니메이션 + 10초 수리 + 듀얼 F12 ====================\n    function getCurScenario() {\n      return ANIM_SCENARIOS.find(s => s.id === currentAnimId) || ANIM_SCENARIOS[0];\n    }\n    function getCurTrack() {\n      return getCurScenario()[currentAnimVariant];\n    }\n\n    function selectAnimScenario(id) {\n      stopAnimPlay();\n      currentAnimId = id;\n      currentAnimVariant = \'bad\';\n      currentAnimStep = 0;\n      renderSubbar();\n      renderAnimAll();\n    }\n\n    function setAnimVariant(variant) {\n      stopAnimPlay();\n      currentAnimVariant = variant;\n      currentAnimStep = 0;\n      renderAnimAll();\n    }\n\n    function animReset() { stopAnimPlay(); currentAnimStep = 0; renderAnimStep(); }\n    function animPrev() { stopAnimPlay(); if (currentAnimStep > 0) currentAnimStep--; renderAnimStep(); }\n    function animNext() {\n      const steps = getCurTrack().steps;\n      if (currentAnimStep < steps.length - 1) { currentAnimStep++; renderAnimStep(); }\n      else { stopAnimPlay(); }\n    }\n    function toggleAnimPlay() {\n      if (animTimer) { stopAnimPlay(); return; }\n      const steps = getCurTrack().steps;\n      if (currentAnimStep >= steps.length - 1) currentAnimStep = 0;\n      renderAnimStep();\n      const speed = Number(document.getElementById(\'animSpeed\').value) || 1400;\n      document.getElementById(\'btnAnimPlay\').textContent = \'⏸ 일시정지\';\n      animTimer = setInterval(() => {\n        if (currentAnimStep < getCurTrack().steps.length - 1) { currentAnimStep++; renderAnimStep(); }\n        else { stopAnimPlay(); }\n      }, speed);\n    }\n    function stopAnimPlay() {\n      if (animTimer) { clearInterval(animTimer); animTimer = null; }\n      const btn = document.getElementById(\'btnAnimPlay\');\n      if (btn) btn.textContent = \'▶ 자동 재생\';\n    }\n    function restartPlayIfRunning() { if (animTimer) { stopAnimPlay(); toggleAnimPlay(); } }\n\n    function selectF12Tab(tab) {\n      currentF12Tab = tab;\n      document.querySelectorAll(\'#f12Tabs .f12-tab\').forEach(b => b.classList.toggle(\'active\', b.dataset.ftab === tab));\n      renderF12Content();\n    }\n\n    function tryRepairChip(idx) {\n      const sc = getCurScenario();\n      const chip = sc.repair.chips[idx];\n      if (!chip) return;\n      if (chip.ok) {\n        repairState[sc.id] = { solved: true, wrongIdx: null, msg: chip.msg };\n        stopAnimPlay();\n        currentAnimVariant = \'good\';\n        currentAnimStep = 0;\n        renderAnimAll();\n        toggleAnimPlay();\n      } else {\n        repairState[sc.id] = { solved: false, wrongIdx: idx, msg: \'❌ \' + chip.msg };\n        renderRepairBar();\n      }\n    }\n\n    function renderRepairBar() {\n      const sc = getCurScenario();\n      const st = repairState[sc.id] || { solved: false, wrongIdx: null, msg: \'\' };\n      const bar = document.getElementById(\'repairBar\');\n      bar.classList.toggle(\'repaired\', !!st.solved);\n      bar.innerHTML = `\n        <div class="repair-top">\n          <span class="repair-prompt">🛠️ 10초 미니 수리 체험 — ${esc(sc.repair.prompt)}</span>\n          <span class="badge ${st.solved ? \'green\' : \'amber\'}">${st.solved ? \'수리 완료 ✓\' : \'수리 대기\'}</span>\n        </div>\n        <div class="repair-chips">\n          ${sc.repair.chips.map((c, idx) => {\n            const cls = st.solved && c.ok ? \'right\' : (st.wrongIdx === idx ? \'wrong\' : \'\');\n            return `<button class="repair-chip mono ${cls}" onclick="tryRepairChip(${idx})">${esc(c.label)}</button>`;\n          }).join(\'\')}\n        </div>\n        ${st.msg ? `<div class="repair-feedback ${st.solved ? \'ok\' : \'\'}">${esc(st.msg)}</div>` : \'\'}\n      `;\n    }\n\n    function renderAnimAll() {\n      const track = getCurTrack();\n      document.getElementById(\'btnVerBad\').className = \'ver-btn \' + (currentAnimVariant === \'bad\' ? \'active-bad\' : \'\');\n      document.getElementById(\'btnVerGood\').className = \'ver-btn \' + (currentAnimVariant === \'good\' ? \'active-good\' : \'\');\n      document.getElementById(\'animCodeBadge\').textContent = track.badge;\n      renderRepairBar();\n      renderAnimStep();\n    }\n\n    function renderAnimStep() {\n      const track = getCurTrack();\n      const steps = track.steps;\n      if (currentAnimStep >= steps.length) currentAnimStep = steps.length - 1;\n      const step = steps[currentAnimStep];\n\n      document.getElementById(\'stepDots\').innerHTML = steps.map((_, i) => `\n        <button class="step-dot ${i === currentAnimStep ? \'active\' : \'\'}" onclick="stopAnimPlay(); currentAnimStep=${i}; renderAnimStep();" title="Step ${i+1}"></button>\n      `).join(\'\');\n\n      const isErr = currentAnimVariant === \'bad\' && (currentAnimStep === steps.length - 1 || step.status.includes(\'🚨\'));\n      const isOkEnd = currentAnimVariant === \'good\' && currentAnimStep === steps.length - 1;\n      const activeLineCls = isErr ? \'active-err\' : isOkEnd ? \'active-ok\' : \'active\';\n\n      document.getElementById(\'animCodeList\').innerHTML = track.code.map((ln, idx) => {\n        const lineNo = idx + 1;\n        const cls = lineNo === step.line ? activeLineCls : \'\';\n        return `\n          <div class="anim-line ${cls}">\n            <div class="anim-ln-no mono">${lineNo}</div>\n            <div class="anim-ln-code mono">${highlightTokens(ln)}</div>\n          </div>\n        `;\n      }).join(\'\');\n\n      const memBox = document.getElementById(\'animMemGrid\');\n      memBox.innerHTML = Object.entries(step.state_box || {}).map(([k, v]) => `\n        <div class="mem-chip">\n          <span class="mem-k">${esc(k)}</span>\n          <span class="mem-v mono">${esc(v)}</span>\n        </div>\n      `).join(\'\');\n\n      const statusBadge = document.getElementById(\'animStatusBadge\');\n      statusBadge.textContent = `Step ${currentAnimStep + 1}/${steps.length} · ${step.status}`;\n      statusBadge.className = \'badge \' + (isErr ? \'red\' : isOkEnd ? \'green\' : \'blue\');\n\n      document.querySelectorAll(\'#zonesGrid .zone-card\').forEach(z => {\n        const zn = Number(z.dataset.z);\n        z.className = \'zone-card\';\n        if (zn === step.zone) z.classList.add(isErr ? \'z-err\' : isOkEnd ? \'z-ok\' : \'z-active\');\n      });\n\n      const pill = document.getElementById(\'particlePill\');\n      const leftPositions = [\'2%\', \'27%\', \'52%\', \'74%\'];\n      pill.style.left = leftPositions[step.zone] || \'2%\';\n      pill.textContent = step.packet;\n      pill.className = \'particle-pill mono \' + (isErr ? \'p-err\' : isOkEnd ? \'p-ok\' : \'\');\n\n      document.getElementById(\'expSyntax\').textContent = step.syntax;\n      document.getElementById(\'expPython\').textContent = \'🐍 Python 비교: \' + step.python;\n      document.getElementById(\'expInternal\').textContent = step.internal;\n\n      const ui = step.ui || {};\n      const itemsHtml = (ui.items && ui.items.length)\n        ? ui.items.map(it => `<div class="mock-ui-item">${esc(it)}</div>`).join(\'\')\n        : `<div style="color:var(--muted); font-size:11.5px; padding:6px 2px;">(표시된 목록 없음)</div>`;\n      const btnHtml = ui.btn ? `<div style="margin-top:6px;"><span class="badge blue">${esc(ui.btn)}</span></div>` : \'\';\n      const bannerHtml = ui.banner\n        ? `<div class="mock-banner ${ui.err ? \'err\' : ui.ok ? \'ok\' : \'\'}">${esc(ui.banner)}</div>`\n        : \'\';\n      document.getElementById(\'mockUiBody\').innerHTML = `\n        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:7px;">\n          <strong>${esc(ui.title || \'미니 화면\')}</strong>\n          <span class="badge mono">${ui.count ?? 0}건</span>\n        </div>\n        ${itemsHtml}\n        ${btnHtml}\n        ${bannerHtml}\n      `;\n\n      currentF12Tab = (step.f12 && step.f12.focus) || \'elements\';\n      document.querySelectorAll(\'#f12Tabs .f12-tab\').forEach(b => b.classList.toggle(\'active\', b.dataset.ftab === currentF12Tab));\n      renderF12Content();\n    }\n\n    function renderF12Content() {\n      const step = getCurTrack().steps[currentAnimStep];\n      const f12 = step.f12 || {};\n      document.getElementById(\'f12Body\').textContent = f12[currentF12Tab] || \'(기록 없음)\';\n    }\n\n    // ==================== MODE 3: 코드 붙여넣기 해부실 ====================\n    function applyPreset(id) {\n      const p = PRESETS.find(x => x.id === id);\n      if (!p) return;\n      document.getElementById(\'labCode\').value = p.code;\n      runLabAnalyze(p.filename);\n    }\n\n    async function runLabAnalyze(filename = \'snippet.jsx\') {\n      if (IS_STANDALONE) return;\n      const code = document.getElementById(\'labCode\').value;\n      const res = await fetch(\'/api/analyze\', {\n        method: \'POST\',\n        headers: { \'Content-Type\': \'application/json\' },\n        body: JSON.stringify({ code, filename })\n      });\n      labResult = await res.json();\n      renderSubbar();\n      renderLabContent();\n    }\n\n    function switchLabTab(tab) {\n      currentLabTab = tab;\n      document.querySelectorAll(\'#labTabs .tab-btn\').forEach(b => b.classList.toggle(\'active\', b.dataset.tab === tab));\n      renderLabContent();\n    }\n\n    function renderLabContent() {\n      if (!labResult) return;\n      const el = document.getElementById(\'labContent\');\n      if (currentLabTab === \'lines\') el.innerHTML = renderLinesHtml(labResult.lines, \'lab-ln\');\n      else if (currentLabTab === \'vocab\') el.innerHTML = renderVocabHtml(labResult.vocab, \'lab\');\n      else if (currentLabTab === \'whatif\') el.innerHTML = renderWhatIfHtml(labResult.what_if);\n      else if (currentLabTab === \'audit\') el.innerHTML = renderFlowAndAuditHtml(labResult.flow_steps, labResult.audits, labResult.health_score, \'lab\');\n    }\n\n    function jumpToLine(scope, lineNo) {\n      if (scope === \'lab\') {\n        switchLabTab(\'lines\');\n        requestAnimationFrame(() => flashLine(\'lab-ln-\' + lineNo));\n      } else {\n        switchDrawerTab(\'lines\');\n        requestAnimationFrame(() => flashLine(\'drw-ln-\' + lineNo));\n      }\n    }\n    function flashLine(domId) {\n      const row = document.getElementById(domId);\n      if (!row) return;\n      row.scrollIntoView({ behavior: \'smooth\', block: \'center\' });\n      row.classList.add(\'flash\');\n      setTimeout(() => row.classList.remove(\'flash\'), 1400);\n    }\n\n    function renderLinesHtml(lines, prefix) {\n      return `<div class="line-list">` + lines.map(l => `\n        <div class="line-row ${l.kind === \'blank\' ? \'blank\' : \'\'}" id="${prefix}-${l.no}">\n          <div class="ln-no mono">${l.no}</div>\n          <div class="ln-code mono">${highlightTokens(l.code || \' \')}</div>\n          <div class="ln-exp">\n            <div>${esc(l.summary)}</div>\n            ${l.py_hint ? `<span class="ln-py mono py-only">🐍 ${esc(l.py_hint)}</span>` : \'\'}\n          </div>\n        </div>\n      `).join(\'\') + `</div>`;\n    }\n\n    function renderVocabHtml(vocab, scope) {\n      if (!vocab.length) return `<div class="card"><div class="kv">감지된 주요 JS·React 문법이 없습니다.</div></div>`;\n      return `<div class="card-grid">` + vocab.map(v => {\n        const cls = v.category === \'React 핵심\' ? \'blue\' : v.category === \'HTTP/API\' ? \'green\' : v.category === \'보안/브라우저\' ? \'red\' : \'amber\';\n        return `\n          <div class="card">\n            <div class="card-head"><span class="card-title mono">${esc(v.token)}</span><span class="badge ${cls}">${esc(v.category)}</span></div>\n            <div class="kv"><strong>뜻:</strong> ${esc(v.plain)}</div>\n            <div class="kv"><strong>비유:</strong> ${esc(v.analogy)}</div>\n            <div class="kv py-only"><strong>🐍 파이썬 비교:</strong> <span class="mono" style="color:var(--purple);">${esc(v.python)}</span></div>\n            <div class="jump-chips">${v.lines.map(n => `<button class="jump-chip mono" onclick="jumpToLine(\'${scope}\', ${n})">L${n}</button>`).join(\'\')}</div>\n          </div>\n        `;\n      }).join(\'\') + `</div>`;\n    }\n\n    function renderWhatIfHtml(items) {\n      if (!items.length) return `<div class="card"><div class="kv">현재 코드에서 생성된 What-If 카드가 없습니다.</div></div>`;\n      return `<div class="card-grid">` + items.map(w => `\n        <div class="card">\n          <div class="card-head"><span class="card-title">${esc(w.title)}</span><span class="badge amber">${esc(w.badge)}</span></div>\n          <div class="kv"><strong>왜 이렇게 쓰나:</strong> ${esc(w.why)}</div>\n          <div class="kv" style="color:#f5c2c0;"><strong>빼먹으면:</strong> ${esc(w.breakage)}</div>\n        </div>\n      `).join(\'\') + `</div>`;\n    }\n\n    function renderFlowAndAuditHtml(steps, audits, score, scope) {\n      const flowHtml = steps.length\n        ? `<div style="font-size:12px; font-weight:700; color:var(--text-2); margin-bottom:8px;">실행 흐름 (클릭 시 이동)</div>\n           <div class="flow-list">` + steps.map((st, idx) => `\n            <div class="flow-step" onclick="jumpToLine(\'${scope}\', ${st.line})">\n              <div style="display:flex; align-items:center; gap:10px;"><span class="step-num">${idx + 1}</span><span style="font-weight:600; font-size:12.5px;">${esc(st.title)}</span></div>\n              <span class="badge mono">L${st.line}</span>\n            </div>\n          `).join(\'\') + `</div>`\n        : \'\';\n      const scoreCls = score >= 85 ? \'green\' : score >= 65 ? \'amber\' : \'red\';\n      const auditCards = audits.length\n        ? `<div class="card-grid">` + audits.map(a => {\n            const cls = a.severity === \'HIGH\' ? \'red\' : a.severity === \'MED\' ? \'amber\' : \'blue\';\n            return `\n              <div class="card" style="border-left:3px solid var(--${cls});">\n                <div class="card-head">\n                  <span class="card-title">${esc(a.title)}</span>\n                  <div style="display:flex; gap:6px; align-items:center;">\n                    <span class="badge ${cls}">${a.severity}</span>\n                    <button class="jump-chip mono" onclick="jumpToLine(\'${scope}\', ${a.line})">L${a.line}</button>\n                  </div>\n                </div>\n                <div class="kv">${esc(a.detail)}</div>\n              </div>\n            `;\n          }).join(\'\') + `</div>`\n        : `<div class="card"><div class="kv" style="color:var(--green);">감지된 주요 버그·보안 위험 패턴이 없습니다.</div></div>`;\n      return flowHtml + `<div style="display:flex; justify-content:space-between; margin:12px 0 8px;"><span style="font-size:12px; font-weight:700; color:var(--text-2);">버그 · 보안(SOC) 자동 점검</span><span class="badge ${scoreCls}">건강 점수 ${score}/100</span></div>` + auditCards;\n    }\n\n    // ==================== MODE 4: React · FastAPI 실시간 지도 ====================\n    async function loadWorkspace(forceRender = false) {\n      if (IS_STANDALONE) return;\n      const res = await fetch(\'/api/workspace\');\n      const data = await res.json();\n      workspaceData = data;\n      lastSignature = data.signature;\n      const dot = document.getElementById(\'watchDot\');\n      const txt = document.getElementById(\'watchText\');\n      dot.classList.toggle(\'demo\', !!data.is_demo);\n      txt.textContent = data.is_demo ? \'내장 데모 모드\' : \'실시간 감시 중\';\n      renderSubbar();\n      if (forceRender || currentMode === \'map\') {\n        renderMap();\n        if (selectedNodeId) renderDrawer();\n      }\n    }\n\n    async function pollWorkspace() {\n      if (IS_STANDALONE || !workspaceData || workspaceData.is_demo) return;\n      try {\n        const res = await fetch(\'/api/workspace\');\n        const data = await res.json();\n        if (data.signature !== lastSignature) {\n          workspaceData = data; lastSignature = data.signature;\n          renderSubbar(); renderMap();\n          if (selectedNodeId) renderDrawer();\n        }\n      } catch (e) {}\n    }\n\n    function getConnectedNodeIds(nodeId) {\n      const set = new Set([nodeId]);\n      if (!workspaceData) return set;\n      workspaceData.edges.forEach(e => { if (e.from === nodeId) set.add(e.to); if (e.to === nodeId) set.add(e.from); });\n      return set;\n    }\n\n    function renderMap() {\n      if (!workspaceData) return;\n      const stage = document.getElementById(\'mapStage\');\n      const svg = document.getElementById(\'edgeLayer\');\n      stage.innerHTML = \'\'; stage.appendChild(svg);\n      const q = mapFilterQuery.trim().toLowerCase();\n      const apiFlowIds = new Set();\n      if (onlyApiFlow) {\n        workspaceData.edges.filter(e => e.kind === \'api\').forEach(e => {\n          apiFlowIds.add(e.from); apiFlowIds.add(e.to);\n          workspaceData.edges.filter(e2 => e2.to === e.from).forEach(e2 => apiFlowIds.add(e2.from));\n        });\n      }\n      const connected = selectedNodeId ? getConnectedNodeIds(selectedNodeId) : null;\n      LANES.forEach(lane => {\n        const laneNodes = workspaceData.nodes.filter(n => {\n          if (n.lane !== lane.id) return false;\n          if (onlyApiFlow && !apiFlowIds.has(n.id)) return false;\n          if (q) {\n            const hay = (n.label + \' \' + n.path + \' \' + (n.hooks||[]).join(\' \') + \' \' + (n.api_calls||[]).map(c=>c.normalized).join(\' \') + \' \' + (n.routes||[]).map(r=>r.path).join(\' \')).toLowerCase();\n            if (!hay.includes(q)) return false;\n          }\n          return true;\n        });\n        const laneEl = document.createElement(\'div\');\n        laneEl.className = \'lane\';\n        laneEl.innerHTML = `<div class="lane-head"><span class="lane-title">${lane.title}</span><span class="lane-sub">${laneNodes.length}</span></div><div class="lane-cards"></div>`;\n        const box = laneEl.querySelector(\'.lane-cards\');\n        if (!laneNodes.length) {\n          box.innerHTML = `<div style="font-size:11.5px; color:var(--muted); padding:8px 4px;">표시할 항목 없음</div>`;\n        } else {\n          laneNodes.forEach(n => {\n            const card = document.createElement(\'div\');\n            card.className = `node-card lane-${n.lane}`;\n            card.dataset.nodeId = n.id;\n            if (selectedNodeId === n.id) card.classList.add(\'selected\');\n            else if (connected && connected.has(n.id)) card.classList.add(\'connected\');\n            else if (connected) card.classList.add(\'dimmed\');\n            const tags = [];\n            if (n.lane === \'backend\') {\n              (n.routes||[]).slice(0,4).forEach(r => tags.push(`<span class="mini-tag route mono">${esc(r.method)} ${esc(r.path)}</span>`));\n            } else {\n              (n.hooks||[]).slice(0,3).forEach(h => tags.push(`<span class="mini-tag hook mono">${esc(h)}</span>`));\n              (n.api_calls||[]).slice(0,2).forEach(c => tags.push(`<span class="mini-tag api mono">${esc(c.method)} ${esc(c.normalized)}</span>`));\n              if (n.high_audits > 0) tags.push(`<span class="mini-tag warn">SOC ${n.high_audits}</span>`);\n            }\n            card.innerHTML = `<div class="node-name">${esc(n.label)}</div><div class="node-path mono">${esc(n.path)}</div><div class="node-tags">${tags.join(\'\')}</div>`;\n            card.onclick = () => selectNode(n.id);\n            box.appendChild(card);\n          });\n        }\n        stage.appendChild(laneEl);\n      });\n      requestAnimationFrame(() => drawEdges());\n    }\n\n    function drawEdges() {\n      const stage = document.getElementById(\'mapStage\');\n      const svg = document.getElementById(\'edgeLayer\');\n      if (!workspaceData || !stage) return;\n      const stageRect = stage.getBoundingClientRect();\n      svg.setAttribute(\'width\', stage.scrollWidth);\n      svg.setAttribute(\'height\', stage.scrollHeight);\n      const defs = `<defs>\n        <marker id="arr-import" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#465a78" /></marker>\n        <marker id="arr-active" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#58a6ff" /></marker>\n        <marker id="arr-api" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#3fb950" /></marker>\n      </defs>`;\n      let paths = \'\';\n      workspaceData.edges.forEach(e => {\n        const elA = stage.querySelector(`[data-node-id="${CSS.escape(e.from)}"]`);\n        const elB = stage.querySelector(`[data-node-id="${CSS.escape(e.to)}"]`);\n        if (!elA || !elB) return;\n        const rA = elA.getBoundingClientRect(), rB = elB.getBoundingClientRect();\n        const x1 = rA.right - stageRect.left, y1 = rA.top + rA.height/2 - stageRect.top;\n        const x2 = rB.left - stageRect.left, y2 = rB.top + rB.height/2 - stageRect.top;\n        const dx = Math.max(36, Math.abs(x2 - x1) * 0.45);\n        const d = x2 >= x1\n          ? `M ${x1} ${y1} C ${x1+dx} ${y1}, ${x2-dx} ${y2}, ${x2} ${y2}`\n          : `M ${rA.left-stageRect.left} ${y1} C ${rA.left-stageRect.left-35} ${y1}, ${rB.right-stageRect.left+35} ${y2}, ${rB.right-stageRect.left} ${y2}`;\n        const isSel = selectedNodeId && (e.from === selectedNodeId || e.to === selectedNodeId);\n        const dimmed = selectedNodeId && !isSel;\n        let stroke = e.kind === \'api\' ? \'#3fb950\' : \'#3a4a63\';\n        let marker = e.kind === \'api\' ? \'url(#arr-api)\' : \'url(#arr-import)\';\n        let width = e.kind === \'api\' ? 2 : 1.3;\n        if (isSel) { stroke = e.kind === \'api\' ? \'#3fb950\' : \'#58a6ff\'; marker = e.kind === \'api\' ? \'url(#arr-api)\' : \'url(#arr-active)\'; width = 2.4; }\n        const opacity = dimmed ? 0.14 : (isSel ? 0.95 : 0.65);\n        const dash = e.kind === \'api\' ? \'stroke-dasharray="5 3"\' : \'\';\n        paths += `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${width}" opacity="${opacity}" ${dash} marker-end="${marker}" />`;\n      });\n      svg.innerHTML = defs + paths;\n    }\n\n    function guessAnimForNode(node) {\n      const txt = (node.path + \' \' + (node.hooks||[]).join(\' \') + \' \' + JSON.stringify(node.api_calls||[])).toLowerCase();\n      if (txt.includes(\'auth\') || txt.includes(\'login\') || txt.includes(\'token\')) return \'anim-soc-auth\';\n      if (txt.includes(\'alert\')) return \'anim-soc-xss\';\n      if (txt.includes(\'delete\') || txt.includes(\'books.js\')) return \'anim-204\';\n      if (txt.includes(\'form\')) return \'anim-form\';\n      if (txt.includes(\'useeffect\')) return \'anim-useeffect\';\n      if (txt.includes(\'card\')) return \'anim-list-key\';\n      return \'anim-usestate\';\n    }\n\n    function selectNode(id) {\n      selectedNodeId = (selectedNodeId === id) ? null : id;\n      document.getElementById(\'mapDrawer\').classList.toggle(\'closed\', !selectedNodeId);\n      renderMap();\n      if (selectedNodeId) renderDrawer();\n    }\n    function closeDrawer() { selectedNodeId = null; document.getElementById(\'mapDrawer\').classList.add(\'closed\'); renderMap(); }\n    function switchDrawerTab(tab) {\n      currentDrawerTab = tab;\n      document.querySelectorAll(\'#drawerTabs .tab-btn\').forEach(b => b.classList.toggle(\'active\', b.dataset.tab === tab));\n      renderDrawer();\n    }\n\n    function renderDrawer() {\n      if (!workspaceData || !selectedNodeId) return;\n      const node = workspaceData.nodes.find(n => n.id === selectedNodeId);\n      if (!node) return;\n      document.getElementById(\'drawerTitle\').textContent = node.label;\n      document.getElementById(\'drawerPath\').textContent = node.path;\n      const box = document.getElementById(\'drawerContent\');\n      const suggestedAnim = guessAnimForNode(node);\n\n      if (node.lane === \'backend\') {\n        const callers = workspaceData.edges.filter(e => e.to === node.id).map(e => {\n          const src = workspaceData.nodes.find(n => n.id === e.from);\n          return src ? `${src.path}  →  ${e.label}` : e.label;\n        });\n        box.innerHTML = `\n          <div class="card-grid">\n            <div class="card">\n              <div class="card-head"><span class="card-title">FastAPI 엔드포인트</span><span class="badge purple">Backend</span></div>\n              ${(node.routes||[]).map(r => `<div class="kv mono"><strong>${esc(r.method)}</strong> ${esc(r.path)} <span style="color:var(--muted);">(${esc(r.handler)})</span></div>`).join(\'\')}\n            </div>\n            <div class="card">\n              <div class="card-head"><span class="card-title">호출하는 React 파일</span><span class="badge green">${callers.length}건</span></div>\n              ${callers.length ? callers.map(c => `<div class="kv mono">${esc(c)}</div>`).join(\'\') : \'<div class="kv">연결된 호출 없음</div>\'}\n            </div>\n            <button class="btn btn-primary" onclick="openAnimFromDict(\'${suggestedAnim}\')">🎬 관련 동작 애니메이션 보기</button>\n            <div class="card"><pre class="mono" style="margin:0; font-size:11.5px; color:#dbe5f1; white-space:pre-wrap;">${esc(node.code)}</pre></div>\n          </div>\n        `;\n        return;\n      }\n\n      const an = node.analysis;\n      if (currentDrawerTab === \'overview\') {\n        const outs = workspaceData.edges.filter(e => e.from === node.id);\n        const ins = workspaceData.edges.filter(e => e.to === node.id);\n        box.innerHTML = `\n          <div class="card-grid">\n            <div class="card">\n              <div class="card-head"><span class="card-title">컴포넌트 · 파일 요약</span><span class="badge blue">${node.line_count}줄</span></div>\n              <div class="kv"><strong>Props:</strong> ${(node.props||[]).length ? node.props.map(p=>`<span class="badge mono">${esc(p)}</span>`).join(\' \') : \'없음\'}</div>\n              <div class="kv"><strong>Hooks:</strong> ${(node.hooks||[]).length ? node.hooks.map(h=>`<span class="badge blue mono">${esc(h)}</span>`).join(\' \') : \'없음\'}</div>\n              <div class="kv"><strong>자식 컴포넌트:</strong> ${(node.child_components||[]).length ? node.child_components.map(c=>`<span class="badge green mono">&lt;${esc(c)} /&gt;</span>`).join(\' \') : \'없음\'}</div>\n              <div class="kv"><strong>API 호출:</strong> ${(node.api_calls||[]).length ? node.api_calls.map(c=>`<span class="badge amber mono">${esc(c.method)} ${esc(c.normalized)}</span>`).join(\' \') : \'없음\'}</div>\n            </div>\n            <div class="card">\n              <div class="card-head"><span class="card-title">연결 관계</span></div>\n              <div class="kv"><strong>사용처 (${ins.length}):</strong> ${ins.length ? ins.map(e=>esc(e.from.replace(/^fe::/,\'\'))).join(\', \') : \'최상위 진입점\'}</div>\n              <div class="kv"><strong>호출 대상 (${outs.length}):</strong> ${outs.length ? outs.map(e=>esc(e.to.replace(/^(fe|be)::/,\'\'))+(e.kind===\'api\'?` [${e.label}]`:\'\')).join(\', \') : \'없음\'}</div>\n            </div>\n            <div style="display:flex; gap:8px; flex-wrap:wrap;">\n              <button class="btn btn-primary" onclick="openAnimFromDict(\'${suggestedAnim}\')">🎬 관련 동작 애니메이션 보기</button>\n              <button class="btn" onclick="sendNodeToLab()">✏️ 코드 해부실로 보내기</button>\n            </div>\n          </div>\n        `;\n      } else if (currentDrawerTab === \'lines\') box.innerHTML = renderLinesHtml(an.lines, \'drw-ln\');\n      else if (currentDrawerTab === \'vocab\') box.innerHTML = renderVocabHtml(an.vocab, \'drawer\') + `<div style="height:12px;"></div>` + renderWhatIfHtml(an.what_if);\n      else if (currentDrawerTab === \'audit\') box.innerHTML = renderFlowAndAuditHtml(an.flow_steps, an.audits, an.health_score, \'drawer\');\n    }\n\n    function sendNodeToLab() {\n      if (!workspaceData || !selectedNodeId) return;\n      const node = workspaceData.nodes.find(n => n.id === selectedNodeId);\n      if (!node || !node.analysis) return;\n      document.getElementById(\'labCode\').value = node.analysis.lines.map(l => l.code).join(\'\\n\');\n      switchMode(\'lab\');\n      runLabAnalyze(node.path);\n    }\n\n    function openFolderModal() {\n      document.getElementById(\'folderMsg\').textContent = \'\';\n      if (workspaceData && !workspaceData.is_demo) {\n        document.getElementById(\'inpReactDir\').value = workspaceData.react_dir || \'\';\n        document.getElementById(\'inpFastapiDir\').value = workspaceData.fastapi_dir || \'\';\n      }\n      document.getElementById(\'folderModal\').classList.add(\'open\');\n    }\n    function closeFolderModal() { document.getElementById(\'folderModal\').classList.remove(\'open\'); }\n    async function saveFolders() {\n      const react_dir = document.getElementById(\'inpReactDir\').value.trim();\n      const fastapi_dir = document.getElementById(\'inpFastapiDir\').value.trim();\n      const res = await fetch(\'/api/config\', {\n        method: \'POST\', headers: { \'Content-Type\': \'application/json\' },\n        body: JSON.stringify({ react_dir, fastapi_dir })\n      });\n      const out = await res.json();\n      if (!res.ok) { document.getElementById(\'folderMsg\').textContent = out.error || \'경로를 확인해 주세요.\'; return; }\n      selectedNodeId = null; closeFolderModal();\n      await loadWorkspace(true); switchMode(\'map\');\n    }\n    async function resetDemoProject() {\n      document.getElementById(\'inpReactDir\').value = \'\';\n      document.getElementById(\'inpFastapiDir\').value = \'\';\n      await saveFolders();\n    }\n  </script>\n</body>\n</html>'


# ==============================================================================
# 7. 로컬 HTTP 서버 (Python 표준 라이브러리 전용)
# ==============================================================================
class AppState:
    def __init__(self, react_dir: Optional[str], fastapi_dir: Optional[str]):
        self.react_dir = react_dir
        self.fastapi_dir = fastapi_dir
        self.lock = threading.Lock()


def make_handler(state: AppState):
    def _safe_json(obj: Any) -> str:
        return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

    page_html = (
        HTML_PAGE
        .replace("__IS_STANDALONE__", "false")
        .replace("__TOKEN_GLOSSARY_JSON__", _safe_json(TOKEN_GLOSSARY))
        .replace("__DICT_ITEMS_JSON__", _safe_json(DICTIONARY_ITEMS))
        .replace("__ANIM_SCENARIOS_JSON__", _safe_json(ANIMATION_SCENARIOS))
        .replace("__PRESETS_JSON__", _safe_json(CODE_PRESETS))
    )
    page_bytes = page_html.encode("utf-8")

    class ReactMapHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_json(self, payload: Any, status: int = 200) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path in ("/", "/index.html"):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(page_bytes)))
                self.end_headers()
                self.wfile.write(page_bytes)
                return

            if parsed.path == "/api/workspace":
                with state.lock:
                    r_dir, f_dir = state.react_dir, state.fastapi_dir
                self._send_json(scan_workspace(r_dir, f_dir))
                return

            self._send_json({"error": "Not found"}, status=404)

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length).decode("utf-8", errors="replace")
            try:
                payload = json.loads(body) if body else {}
            except json.JSONDecodeError:
                self._send_json({"error": "잘못된 JSON 요청입니다."}, status=400)
                return

            if parsed.path == "/api/analyze":
                code = str(payload.get("code", ""))
                filename = str(payload.get("filename", "snippet.jsx"))
                self._send_json(analyze_js_code(code, filename))
                return

            if parsed.path == "/api/config":
                r_dir = str(payload.get("react_dir", "")).strip() or None
                f_dir = str(payload.get("fastapi_dir", "")).strip() or None
                if r_dir and not Path(r_dir).expanduser().is_dir():
                    self._send_json({"error": f"React 폴더를 찾을 수 없습니다: {r_dir}"}, status=400)
                    return
                if f_dir and not Path(f_dir).expanduser().is_dir():
                    self._send_json({"error": f"FastAPI 폴더를 찾을 수 없습니다: {f_dir}"}, status=400)
                    return
                with state.lock:
                    state.react_dir = r_dir
                    state.fastapi_dir = f_dir
                self._send_json({"ok": True, "react_dir": r_dir, "fastapi_dir": f_dir})
                return

            self._send_json({"error": "Not found"}, status=404)

    return ReactMapHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="ReactMap Studio v2.0 — React · JS 종합 사전 & 동작 애니메이션")
    parser.add_argument("--react", dest="react_dir", default=None, help="감시할 React 프로젝트 폴더 경로 (생략 시 내장 데모)")
    parser.add_argument("--fastapi", dest="fastapi_dir", default=None, help="연결할 FastAPI 백엔드 폴더 경로 (선택)")
    parser.add_argument("--port", type=int, default=8765, help="로컬 서버 포트 (기본값: 8765)")
    parser.add_argument("--no-open", action="store_true", help="브라우저 자동 열기 비활성화")
    args = parser.parse_args()

    state = AppState(args.react_dir, args.fastapi_dir)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(state))
    url = f"http://127.0.0.1:{args.port}"

    print("=" * 68)
    print(f"  ReactMap Studio v2.0 실행됨 -> {url}")
    print("  [포함 기능] 28종 종합 문법 사전 · 8종 동작 애니메이션 · 10초 수리 ·")
    print("              가상 F12 듀얼 뷰 · 코드 해부실 · React·FastAPI 실시간 지도")
    print(f"  React 폴더   : {args.react_dir or '(내장 데모 프로젝트)'}")
    print(f"  FastAPI 폴더 : {args.fastapi_dir or '(내장 데모 / 선택 연결)'}")
    print("  종료하려면 Ctrl + C 를 누르세요.")
    print("=" * 68)

    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nReactMap Studio v2.0을 종료했습니다.")
        server.server_close()


if __name__ == "__main__":
    main()
