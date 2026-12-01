#pragma once
#include <cstddef>
#include <cstdlib>
#include <memory>
#include <new>
#include <type_traits>

// Diagnostic storage only: the preferred allocator and fallback must return
// malloc-compatible, suitably aligned memory. Never use for ISR/DMA buffers.
template<typename T, std::size_t N>
struct IoHomeDiagnosticArrayDeleter {
    void operator()(T *data)const {
        if(!data)return;
        for(std::size_t i=0;i<N;++i)data[i].~T();
        std::free(data);
    }
};
template<typename T, std::size_t N>
using IoHomeDiagnosticArray=std::unique_ptr<T[],IoHomeDiagnosticArrayDeleter<T,N>>;

template<typename T, std::size_t N>
IoHomeDiagnosticArray<T,N> ioHomeAllocateDiagnosticArray(
    void *(*preferred)(std::size_t),void *(*fallback)(std::size_t)=std::malloc) {
    static_assert(N>0&&N<=std::size_t(-1)/sizeof(T),"bounded diagnostic array");
    static_assert(std::is_nothrow_default_constructible<T>::value,"diagnostic construction must not throw");
    void *storage=preferred?preferred(N*sizeof(T)):nullptr;
    if(!storage&&fallback)storage=fallback(N*sizeof(T));
    if(!storage)return {};
    auto *data=static_cast<T*>(storage);
    for(std::size_t i=0;i<N;++i)::new (static_cast<void*>(data+i)) T{};
    return IoHomeDiagnosticArray<T,N>(data);
}
