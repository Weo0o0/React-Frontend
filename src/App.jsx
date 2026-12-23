import { Route, Routes } from "react-router";
import Layout from "./components/Layout";
import BookListPage from "./pages/BookListPage";
import BookDetailPage from "./pages/BookDetailPage";
import NotFoundPage from "./pages/NotFoundPage";
import LoginPage from "./pages/LoginPage";
import SignupPage from "./pages/SignupPage";
import BookFormPage from "./pages/BookFormPage";
import RequireAuth from "./auth/RequireAuth";
import MyLoansPage from "./pages/MyLoansPage";
import XssLab from "./pages/XssLab";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<BookListPage />} />
        <Route path="books/:bookId" element={<BookDetailPage />} />
        <Route path="books/new" element={<RequireAuth><BookFormPage/></RequireAuth>} />
        <Route path="books/:bookId/edit" element={<RequireAuth><BookFormPage/></RequireAuth>} />
        <Route path="loans" element={<RequireAuth><MyLoansPage /></RequireAuth>} />
        <Route path="login" element={<LoginPage />} />
        <Route path="signup" element={<SignupPage />} />
        <Route path="xss" element={<XssLab />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
