import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { signup } from '../api/auth';
import SignupPage from './SignupPage';

// ../api/auth 모듈의 signup 함수를 가짜(mock) 함수로 대체합니다.
vi.mock('../api/auth', () => ({
    signup: vi.fn(),
}));

function renderSignup() {
    return render(
        <MemoryRouter>
            <SignupPage />
        </MemoryRouter>,
    );
}

describe('SignupPage', () => {
    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('비밀번호와 비밀번호 확인이 다르면 오류 문구를 보여 주고 가입 요청을 보내지 않는다', async () => {
        const user = userEvent.setup();
        renderSignup();

        // 1. 이메일과 서로 다른 비밀번호 두 개를 입력합니다.
        await user.type(screen.getByLabelText('이메일'), 'newuser@example.com');
        await user.type(screen.getByLabelText('비밀번호'), 'secret-1234');
        await user.type(screen.getByLabelText('비밀번호 확인'), 'different-5678');

        // 2. 실제 버튼 텍스트인 '가입하기'를 클릭합니다.
        await user.click(screen.getByRole('button', { name: '가입하기' }));

        // 3. ErrorMessage 컴포넌트에 렌더링되는 실제 오류 문구를 검증합니다.
        expect(await screen.findByRole('alert')).toHaveTextContent('비밀번호 확인이 일치하지 않습니다.');

        // 4. 클라이언트 검증에서 막혔으므로 signup API가 호출되지 않았는지 확인합니다.
        expect(signup).not.toHaveBeenCalled();
    });
});

