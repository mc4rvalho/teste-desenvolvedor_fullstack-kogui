import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';
import { TestBed } from '@angular/core/testing';

import { App } from './app';

describe('App', () => {
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('renders the public catalog and the capybara good-luck message', () => {
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    http.expectOne(
      (request) => request.url === 'http://localhost:8000/api/books' && request.params.get('page') === '1',
    ).flush([]);
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('.hero h1')?.textContent).toContain('Histórias que');
    expect(fixture.nativeElement.querySelector('.footer-capivara img')?.getAttribute('alt'))
      .toContain('capivara');
    expect(fixture.nativeElement.querySelector('.footer-capivara')?.textContent).toContain('Boa sorte!');
  });
});
