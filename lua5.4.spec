%define major 5.4
%define oname lua
%define libname %mklibname %{oname} %{major}
%define devname %mklibname %{oname} %{major} -d

Summary:	Lua 5.4 compatibility runtime
Name:		lua5.4
Version:	5.4.9
Release:	1
License:	MIT
Group:		Development/Other
Url:		https://www.lua.org/
Source0:	http://www.lua.org/ftp/lua-%{version}.tar.gz
Patch0:		lua-5.4.6-dynlib.patch
Patch1:		lua-5.2.0-modules_path.patch
Patch2:		lua52-compat-old-versions.patch
BuildRequires:	make
BuildRequires:	pkgconfig(readline)
BuildRequires:	pkgconfig(ncursesw)

%description
Lua 5.4 interpreter and compatibility runtime. The default Lua is 5.5.
This package remains so binaries linked against liblua.so.5.4, including
rpm on znver1, keep running.

%files
%doc doc/*.html
%doc doc/*.css
%doc doc/*.png
%doc README
%dir %{_libdir}/lua/%{major}
%dir %{_datadir}/lua/%{major}
%{_bindir}/lua%{major}
%{_bindir}/luac%{major}
%{_mandir}/man1/lua%{major}.1*
%{_mandir}/man1/luac%{major}.1*

#----------------------------------------------------------------------------

%package -n %{libname}
Summary:	Lua 5.4 shared library
Group:		Development/Other

%description -n %{libname}
Shared library for embedding Lua 5.4. The SONAME is liblua.so.5.4, which
the default Lua 5.5 package no longer ships.

%files -n %{libname}
%{_libdir}/liblua.so.%{major}*

#----------------------------------------------------------------------------

%package -n %{devname}
Summary:	Headers for embedding Lua 5.4
Group:		Development/Other
Requires:	%{libname} = %{EVRD}
Requires:	%{name} = %{EVRD}
Provides:	lua%{major}-devel = %{EVRD}

%description -n %{devname}
Headers and the lua5.4 pkg-config file. Paths stay beside the default
Lua 5.5 development files.

%files -n %{devname}
%{_includedir}/lua%{major}/
%{_libdir}/pkgconfig/lua%{major}.pc
%{_libdir}/liblua%{major}.so

#----------------------------------------------------------------------------

%prep
%autosetup -p1 -n lua-%{version}

sed -i -e "s|/usr/local|%{_prefix}|g" Makefile
sed -i -e "s|/lib|/%{_lib}|g" Makefile
sed -i -e "s|/usr/local|%{_prefix}|g" src/luaconf.h
sed -i -e "s|/lib|/%{_lib}|g" src/luaconf.h
sed -i -e "s|/man/man1|/share/man/man1|g" Makefile
sed -i -e "s|\$(V)|%{major}|g" src/Makefile
sed -i -e "s|gcc|%{__cc}|g" src/Makefile

%build
%setup_compile_flags
sed -i 's/-lncurses/-lncursesw/g' */Makefile
%make_build CC="%{__cc}" linux CFLAGS="${CFLAGS} -fPIC -DLUA_USE_LINUX" MYLDFLAGS="${LDFLAGS}"

%install
%make_install INSTALL_TOP=%{buildroot}%{_prefix} \
	INSTALL_INC=%{buildroot}%{_includedir}/lua%{major} \
	INSTALL_LIB=%{buildroot}%{_libdir} \
	INSTALL_MAN=%{buildroot}%{_mandir}/man1 \
	INSTALL_LMOD=%{buildroot}%{_datadir}/lua/%{major} \
	INSTALL_CMOD=%{buildroot}%{_libdir}/lua/%{major}

# The static archive and the unversioned liblua.so belong to Lua 5.5.
rm -f %{buildroot}%{_libdir}/liblua.a
rm -f %{buildroot}%{_libdir}/liblua.so

install -m 755 src/liblua.so.%{major} %{buildroot}%{_libdir}/
ln -s liblua.so.%{major} %{buildroot}%{_libdir}/liblua%{major}.so

mv %{buildroot}%{_bindir}/lua %{buildroot}%{_bindir}/lua%{major}
mv %{buildroot}%{_bindir}/luac %{buildroot}%{_bindir}/luac%{major}
mv %{buildroot}%{_mandir}/man1/lua.1 %{buildroot}%{_mandir}/man1/lua%{major}.1
mv %{buildroot}%{_mandir}/man1/luac.1 %{buildroot}%{_mandir}/man1/luac%{major}.1

mkdir -p %{buildroot}%{_libdir}/pkgconfig
cat > %{buildroot}%{_libdir}/pkgconfig/lua%{major}.pc << EOF
prefix=%{_prefix}
exec_prefix=%{_prefix}
includedir=%{_includedir}/lua%{major}
libdir=%{_libdir}

Name: Lua %{major}
Description: Lua %{major} compatibility library
Version: %{version}
Libs: -L%{_libdir} -llua%{major} -lm
Cflags: -I%{_includedir}/lua%{major}
EOF
