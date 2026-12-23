import { useState } from 'react';

const EMPTY = { title: '', author: '', price: '' };

// 입력 칸의 값을 state와 연결한 제어 컴포넌트입니다.
export default function AddBookForm({ onAdd }) {
    const [form, setForm] = useState(EMPTY);
    const [error, setError] = useState('');

    function handleChange(event) {
        // 이벤트가 발생한 요소의 name과 value 속성의 값을 반환 
        const { name, value } = event.target;
        // { [name]: value } => 계산된 속성명 = 변수의 값을 객체의 속성 이름으로 사용하는 것
        //                      name 변수가 "title"을 값으로 가지면 { title: value } 형태가 됨
        setForm((prev) => ({ ...prev, [name]: value }));
    }

    function handleSubmit(event) {
        event.preventDefault(); // 페이지 새로고침을 막습니다.
        const price = Number(form.price); // 입력값은 항상 문자열이므로 숫자로 바꿉니다.
        if (!form.title.trim() || !form.author.trim()) {
            setError('제목과 저자를 입력합니다.');
            return;
        }
        if (form.price === '' || !Number.isInteger(price) || price < 0) {
            setError('가격은 0 이상의 정수입니다.');
            return;
        }
        // { price } => 단축속성명 = 객체 속성의 이름과 속성의 값을 가지고 있는 변수의 이름이 동일한 경우
        //                         속성의 이름을 생략하는 것
        onAdd({ title: form.title.trim(), author: { name: form.author.trim() }, price });
        
        // 검색 조건을 부모 컴포넌트로 전달 후 초기화
        setForm(EMPTY);
        setError('');
    }

    return (
        <form onSubmit={handleSubmit}>
            <input name="title" placeholder="제목" value={form.title} onChange={handleChange} />
            <input name="author" placeholder="저자" value={form.author} onChange={handleChange} />
            <input name="price" type="number" placeholder="가격" value={form.price} onChange={handleChange} />
            <button type="submit">추가</button>
            {error && <p role="alert">{error}</p>}
        </form>
    );
}
