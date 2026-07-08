interface HeaderProps {
  variant: 'light' | 'dark';
  title: string;
}

const bgMap = {
  light: 'bg-white',
  dark: 'bg-gray-900',
};

const textMap = {
  light: 'text-gray-800',
  dark: 'text-white',
};

export function Header({ variant, title }: HeaderProps) {
  return (
    <header
      className={`${bgMap[variant]} ${textMap[variant]} flex items-center justify-between px-6 py-4 shadow-sm`}
    >
      <h1 className="text-xl font-bold">{title}</h1>
      <nav className="flex items-center gap-4">
        <a href="/" className="text-sm text-blue-500 hover:text-blue-600">
          Home
        </a>
        <a href="/about" className="text-sm text-blue-500 hover:text-blue-600">
          About
        </a>
      </nav>
    </header>
  );
}
